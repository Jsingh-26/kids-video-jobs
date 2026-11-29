"""Partial check of a video when every Gemini model is out of daily quota. No API, no quota.

    python3 tools/local_check.py <media[,media]> <out.txt> <frames_dir> [context.txt|.srt ...]

Measures what can be measured without a model that watches: format, black or frozen stretches,
silent gaps, loudness and peaks, what the narration really says (open-source Whisper) against the
script, and caption timing against the spoken words. It also saves contact sheets of frames to
<frames_dir> so Claude can look at the pictures. It cannot judge motion, voice tone, pronunciation
or how the mix feels: that waits for the Gemini catch-up after the daily reset.
Needs ffmpeg; Whisper needs faster-whisper (skipped with a note if missing).
"""
import difflib, json, os, re, subprocess, sys

media_arg, out_path, frames_dir, *context = sys.argv[1:]
media = media_arg.split(",")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
lines = []


def say(s=""):
    lines.append(s)
    print(s)


def run(args):
    return subprocess.run(args, capture_output=True, text=True).stderr + ""


def probe(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                       capture_output=True, text=True)
    return json.loads(p.stdout or "{}")


def spans(log, start_key, end_key):
    starts = [float(x) for x in re.findall(start_key + r"[:=]\s*([\d.]+)", log)]
    ends = [float(x) for x in re.findall(end_key + r"[:=]\s*([\d.]+)", log)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


def fmt(t):
    return "end" if t is None else f"{int(t // 60)}:{t % 60:04.1f}"


def srt_cues(path):
    cues = []
    for block in open(path, encoding="utf-8").read().strip().split("\n\n"):
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)\s*\n(.*)", block, re.S)
        if m:
            g = [int(x) for x in m.groups()[:8]]
            cues.append((g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000,
                         g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000, " ".join(m.group(9).split())))
    return cues


script = next((c for c in context if c.endswith(".txt") and "script" in os.path.basename(c)), None) \
    or next((c for c in context if c.endswith(".txt")), None)
captions = next((c for c in context if c.endswith(".srt")), None)
os.makedirs(frames_dir, exist_ok=True)

for path in media:
    name = os.path.basename(path)
    info = probe(path)
    dur = float(info.get("format", {}).get("duration", 0) or 0)
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    say(f"## {name}")
    if v:
        fps = v.get("avg_frame_rate", "0/1")
        say(f"- Format: {v.get('width')}x{v.get('height')}, {fps} fps, {dur:.1f} s, "
            f"{'with' if a else 'NO'} audio track")
        log = run(["ffmpeg", "-v", "info", "-i", path, "-vf", "blackdetect=d=0.4:pix_th=0.10,freezedetect=n=0.003:d=3",
                   "-an", "-f", "null", "-"])
        black = spans(log, "black_start", "black_end")
        frozen = spans(log, "freeze_start", "freeze_end")
        say("- Black frames: " + (", ".join(f"{fmt(s)}-{fmt(e)}" for s, e in black) or "none"))
        say("- Still for 3 s or more (fine if it's a hold, a problem if it's a stall): "
            + (", ".join(f"{fmt(s)}-{fmt(e)}" for s, e in frozen) or "none"))
        # Contact sheets: about 48 frames over the whole film, each stamped with its time.
        step = max(2.0, dur / 48)
        portrait = int(v.get("height", 0)) > int(v.get("width", 1))
        w = 270 if portrait else 480
        cols, rows = (6, 2) if portrait else (4, 3)
        sheet = os.path.join(frames_dir, f"{os.path.splitext(name)[0]}-sheet-%02d.jpg")
        run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf",
             f"fps=1/{step:.3f},scale={w}:-2,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=18:"
             f"fontcolor=red:box=1:boxcolor=white@0.7,tile={cols}x{rows}:padding=4:color=white",
             "-q:v", "4", sheet])
        run(["ffmpeg", "-v", "error", "-y", "-i", path, "-frames:v", "1", "-q:v", "3",
             os.path.join(frames_dir, f"{os.path.splitext(name)[0]}-first-frame.jpg")])
        say(f"- Contact sheets: one frame every {step:.1f} s, saved in {frames_dir}/ for Claude to look at")
    else:
        say(f"- Audio only, {dur:.1f} s")
    if not a and not v:
        continue
    if a:
        log = run(["ffmpeg", "-v", "info", "-i", path, "-af", "silencedetect=noise=-45dB:d=1.5", "-vn", "-f", "null", "-"])
        sil = spans(log, "silence_start", "silence_end")
        say("- Silent gaps of 1.5 s or more: " + (", ".join(f"{fmt(s)}-{fmt(e)}" for s, e in sil) or "none"))
        log = run(["ffmpeg", "-v", "info", "-i", path, "-af", "loudnorm=print_format=json", "-vn", "-f", "null", "-"])
        try:
            ln = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
            i, tp = float(ln["input_i"]), float(ln["input_tp"])
            note = "ok for YouTube" if -16 <= i <= -12 and tp <= -1 else "outside -16 to -12 LUFS or peaks above -1 dB"
            say(f"- Loudness: {i:.1f} LUFS, true peak {tp:.1f} dB ({note})")
        except Exception:
            say("- Loudness: could not measure")

        try:
            from whisper_stt import words, paragraphs, align
            ws = words(path)
        except Exception as e:
            say(f"- Spoken words: Whisper not available ({e})")
            continue
        if script:
            spoken = [w for w, _, _ in ws]
            text = open(script, encoding="utf-8").read()
            norm = lambda t: re.sub(r"[^\w']", "", t.lower()).strip("'")
            a_, b_ = [norm(t) for t in text.split() if norm(t)], [norm(t) for t in spoken if norm(t)]
            sm = difflib.SequenceMatcher(None, a_, b_, autojunk=False)
            diffs = [f"script '{' '.join(a_[i1:i2])}' / heard '{' '.join(b_[j1:j2])}'"
                     for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
            say(f"- Narration vs script: {sm.ratio() * 100:.0f}% match"
                + (" (Whisper mishears names, so check these by ear):" if diffs else ", every word heard"))
            for d in diffs[:20]:
                say(f"  - {d}")
        else:
            say("- What the narration says (no script given):")
            say("  " + paragraphs(ws).replace("\n\n", "\n  "))
        if captions and ws:
            cues = srt_cues(captions)
            span = align(ws, [c[2] for c in cues])
            late = []
            for (s, e, t), sp in zip(cues, span):
                if sp is None:
                    late.append(f"{fmt(s)} '{t[:40]}' not heard")
                    continue
                off = s - ws[sp[0]][1]
                if abs(off) > 0.4:
                    late.append(f"{fmt(s)} '{t[:40]}' shows {abs(off):.1f} s {'late' if off > 0 else 'early'}")
            say(f"- Captions: {len(cues)} cues, " + ("all within 0.4 s of the voice" if not late else
                                                      f"{len(late)} off by more than 0.4 s:"))
            for l in late[:15]:
                say(f"  - {l}")
    say()

say("Not checked without Gemini: motion and animation smoothness, voice tone and pronunciation, how "
    "the music sits under the voice, and fine sound-to-picture sync.")
os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
open(out_path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
