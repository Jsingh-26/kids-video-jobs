#!/usr/bin/env python3
"""Cut ACHOO! (v2 edit list edl-v2.json: clip, in, out, speed, optional "rev") from the Veo clips: trims, the Glow Films mark, the GIFFY end card, Veo's own sound evened out,
a soft music bed, and Reel loudness (-15 LUFS, true peak under -2 dBTP).
  python3 build.py CLIPDIR OUT.mp4 MUSIC.mp3 THEME.flac
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
clips, out, music, theme = sys.argv[1:5]
# (clip, in, out) in seconds: shot order of the story document
EDL = json.load(open(os.path.join(HERE, os.environ.get('EDL', 'edl.json'))))
FONT = os.path.join(HERE, 'Caveat-Bold.ttf')


def sh(*c):
    subprocess.run(c, check=True)


tmp = tempfile.mkdtemp()
parts = []
for i, row in enumerate(EDL):
    name, a, b = row[:3]
    speed = row[3] if len(row) > 3 else 1.0
    rev = len(row) > 4 and row[4] == 'rev'
    p = f'{tmp}/p{i:02d}.mp4'
    vf = ('reverse,' if rev else '') + (f'setpts=PTS/{speed},' if speed != 1.0 else '') + 'scale=1080:1920,fps=24,format=yuv420p'
    af = ('areverse,' if rev else '') + (f'atempo={speed},' if speed != 1.0 else '')
    if i == 0:   # "Glow Films" mark, top left, first 1.2 s
        vf += (f",drawtext=fontfile={FONT}:text='Glow Films':fontsize=88:fontcolor=white:borderw=5:"
               f"bordercolor=0x22150F:x=60:y=260:enable='lt(t,1.2)'")
    sh('ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-to', str(b), '-i', f'{clips}/{name}.mp4', '-vf', vf,
       '-af', af + 'loudnorm=I=-22:TP=-4:LRA=11,aresample=48000,afade=t=in:d=0.03',
       '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', p)
    parts.append(p)

# end card from the last story frame
last = f'{tmp}/last.jpg'
sh('ffmpeg', '-v', 'error', '-y', '-sseof', '-0.1', '-i', parts[-1], '-frames:v', '1', '-q:v', '2', last)
sh(sys.executable, os.path.join(HERE, 'endcard.py'), last, f'{tmp}/end')
endv = f'{tmp}/end.mp4'
sh('ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{tmp}/end/end_%03d.png', '-i', theme,
   '-filter_complex', '[1:a]atrim=0:3,afade=t=out:st=2.4:d=0.6,loudnorm=I=-20:TP=-4,aresample=48000[a]',
   '-map', '0:v', '-map', '[a]', '-t', '3', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p',
   '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', endv)
parts.append(endv)

lst = f'{tmp}/list.txt'
open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
story = f'{tmp}/story.mp4'
sh('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', story)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', story],
                           capture_output=True, text=True).stdout)
# music bed under the story only (not the end card), soft, faded
bed_end = dur - 3.0
sh('ffmpeg', '-v', 'error', '-y', '-i', story, '-i', music, '-filter_complex',
   f'[1:a]atrim=0:{bed_end:.2f},asetpts=PTS-STARTPTS,loudnorm=I=-30:TP=-8,afade=t=in:d=0.6,'
   f'afade=t=out:st={bed_end - 1.2:.2f}:d=1.2,aresample=48000[m];'
   '[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-2:LRA=9[a]',
   '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', out)
print('built', out, round(dur, 2), 's')
