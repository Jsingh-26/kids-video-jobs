"""Press 1, Run A (Kaggle, GPU T4 x2, about 5 h cap): Bronze Age ship at dusk, Blender 5.3 Cycles on the GPUs.
  (a) speed test: frame 96 at 1080p, 128 and 512 spp, with depth, mist and ship-mask passes (OptiX, OIDN), one T4 each
  (b) route 3 "stretched 3D": the 8 s shot's every 4th frame (48 keyframes) at 1080p/64, 720p/128 and 1080p/32 spp
  (c) sea-and-sky plates with the ship hidden at 5 sun heights (blue hour to late afternoon), 1080p 256 spp, with depth
Everything goes to /kaggle/working (the private kernel's output) as it finishes; report.json and frame_times.jsonl hold the
timings. In-between frames and upscaling for route 3 happen later, off Kaggle.
usage: run_a.py [BUDGET_HOURS] [small]   (small = the dry-run settings: tiny frames, few samples, CPU)
"""
import glob, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from common import say

BUDGET_H = float(sys.argv[1]) if len(sys.argv) > 1 else 5.0
SMALL = 'small' in sys.argv[2:]
DEADLINE = C.T_START + BUDGET_H * 3600 - 15 * 60          # 15 min kept for previews and the summary
HARD_END = C.T_START + BUDGET_H * 3600
KEY = 96
KEYS = list(range(1, 193, 4))                              # 48 keyframes of the 192-frame shot
SUNS = [-2.0, 1.5, 3.5, 8.0, 15.0]                         # degrees: blue hour, sunset, the shot's dusk, golden hour, late afternoon
if SMALL:
    KEYS, SUNS = KEYS[:4], [-2.0, 3.5]


def res(w, h, spp):
    return (320, 180, 4) if SMALL else (w, h, spp)


def main():
    rep = C.Report('press1-run-a')
    gpus = C.gpu_info()
    rep.set('gpus', gpus)
    rep.set('budget_h', BUDGET_H)
    say('RUN A', 'budget', BUDGET_H, 'h', 'GPUs', gpus, 'small' if SMALL else '')
    rep.stage('setup', bpy_install_s=C.setup_bpy())
    C.prepare_scene(rep)
    t = time.time()
    skies = {el: C.bake_sky(el) for el in SUNS}
    rep.stage('prep', sky_bakes_s=round(time.time() - t, 1), skies=skies)
    devices = ['cpu'] if (SMALL or not gpus) else list(range(len(gpus)))
    dev = C.probe_device(rep, devices)
    rep.set('device_options', dev)
    O = C.OUT
    jobs = []
    # (a) speed test, the two sample counts side by side (one T4 each, so each time is one card's time)
    for spp in (128, 512):
        w, h, s = res(1920, 1080, spp)
        jobs.append(C.Job(f'a_speed_{spp}spp', f'{O}/a_speed/key{spp}', w, h, s, [KEY], ['exr=1', 'mask=1'], stage='a_speed'))
    # (b) route 3: each set split in chunks of 12 frames so both cards share it
    for name, (w, h, spp) in (('1080p64', (1920, 1080, 64)), ('720p128', (1280, 720, 128)), ('1080p32', (1920, 1080, 32))):
        w, h, spp = res(w, h, spp)
        for k in range(0, len(KEYS), 12):
            jobs.append(C.Job(f'b_{name}_{k // 12 + 1}', f'{O}/b_route3_{name}/f', w, h, spp, KEYS[k:k + 12], ['exr=1', 'mask=1'],
                              stage='b_route3'))
    # (c) plates, ship hidden, one still per sun height
    for el in SUNS:
        w, h, spp = res(1920, 1080, 256)
        jobs.append(C.Job(f'c_plate_el{el:g}', f'{O}/c_plates/el{el:g}', w, h, spp, [KEY], ['exr=1', 'ship=0'],
                          env={'GLOW_SUN_EL': str(el), 'GLOW_SKY': skies[el]}, stage='c_plates'))
    rep.set('jobs_planned', [j.name for j in jobs])
    t = time.time()
    done = C.run_jobs(jobs, devices, dev, DEADLINE, rep)
    rep.set('jobs', done)
    rep.stage('render', wall_s=round(time.time() - t, 1))
    previews(rep)
    summary(rep)
    say('RUN A DONE', done)


def previews(rep):
    """Graded PNGs for the stills and three frames of each route-3 set; quick ungraded keyframe movies (6 fps) per set."""
    t = time.time()
    picks = sorted(glob.glob(f'{C.OUT}/a_speed/*.exr') + glob.glob(f'{C.OUT}/c_plates/*.exr'))
    for d in sorted(glob.glob(f'{C.OUT}/b_route3_*')):
        ex = sorted(glob.glob(d + '/*.exr'))
        picks += [ex[i] for i in sorted({0, len(ex) // 2, len(ex) - 1}) if ex]
    for p in picks:
        if time.time() > HARD_END - 5 * 60:
            break
        C.sh(f'{C.PY} -W ignore exrpreview.py {p} {p[:-4]}_preview', cwd=C.WORK, check=False, quiet=True)
    ff = C.ffmpeg()
    for d in sorted(glob.glob(f'{C.OUT}/b_route3_*')):
        if time.time() > HARD_END - 3 * 60:
            break
        q = os.path.join(C.SCRATCH, 'quick', os.path.basename(d))
        os.makedirs(q, exist_ok=True)
        ex = sorted(glob.glob(d + '/f_*.exr'))
        for i, p in enumerate(ex):
            C.sh(f'{C.PY} -W ignore exrpreview.py {p} {q}/q{i:03d} grade=0', cwd=C.WORK, check=False, quiet=True)
            for extra in glob.glob(f'{q}/q{i:03d}_*.png'):
                os.remove(extra)
        if ex:
            C.sh(f'{ff} -y -v error -framerate 6 -i {q}/q%03d.png -c:v libx264 -pix_fmt yuv420p -crf 16 {d}_keys_6fps.mp4', check=False)
    rep.stage('previews', s=round(time.time() - t, 1))


def summary(rep):
    """seconds per frame per setting: median single-card render time, and the effective time with both cards busy"""
    import json, statistics
    recs = [json.loads(l) for l in open(os.path.join(C.OUT, 'frame_times.jsonl'))] if os.path.exists(
        os.path.join(C.OUT, 'frame_times.jsonl')) else []
    rows = {}
    for r in recs:
        k = f"{r['stage']} {r['w']}x{r['h']} {r['spp']}spp" + (' plate' if 'plate' in r['job'] else '')
        rows.setdefault(k, []).append(r)
    out = {}
    for k, rs in rows.items():
        ren = [r['render_s'] for r in rs]
        tot = [r['render_s'] + r['set_s'] for r in rs]
        out[k] = {'frames': len(rs), 'median_render_s': round(statistics.median(ren), 1),
                  'median_set_plus_render_s': round(statistics.median(tot), 1),
                  'two_cards_effective_s_per_frame': round(statistics.median(tot) / max(1, len(set(r['device'] for r in rs))), 1)}
    rep.set('summary', out)
    lines = ['Press 1 Run A summary (seconds per frame)', ''] + [f'{k}: {v}' for k, v in sorted(out.items())]
    open(os.path.join(C.OUT, 'SUMMARY.txt'), 'w').write('\n'.join(lines) + '\n')
    say('\n'.join(lines))


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        import traceback
        say('RUN A STOPPED WITH AN ERROR:', traceback.format_exc()[-3000:])
        raise
