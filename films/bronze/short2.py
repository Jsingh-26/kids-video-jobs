"""Lost Worlds film 2 (The Bronze Age Collapse), second Short: the Uluburun shipwreck and its tin (script 7, spare
Short 3, rebuilt from the film's own voice only: the second sentence of p6, the first sentence of p8, p9 and the first
sentence of p10). Light on purpose: a sunken ship full of treasure, and tin that crossed half a continent.
Goes out after the film, Tue Jan 12, 9:30 PM IST, on YouTube and as an Instagram Reel.

Same layout and sound as shorts.py (hook band at the top, picture in the middle, captions in a paper box at
72.5%-77.8% of the height, end card pointing to the full film); the film's frames are drawn with the film's own code
(render.py's ink2.to_image(myth.frame_at(t))), so no film.mp4 is needed.

  python3 short2.py STEMS_DIR OUT_DIR
STEMS_DIR holds voice_stem.wav and music_stem.wav (finish.py writes them first, before it needs any picture).
"""
import os, shutil, sys
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STEMS, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
for s in ('voice_stem.wav', 'music_stem.wav'):
    if not os.path.exists(os.path.join(OUT, s)):
        os.symlink(os.path.abspath(os.path.join(STEMS, s)), os.path.join(OUT, s))
sys.argv = [sys.argv[0], OUT]
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'src'))
import shorts                       # noqa: E402  (reads sys.argv[1] as its output folder)
import ink2, myth                   # noqa: E402

T = shorts.T
FPS = shorts.FPS

# crops read off film frames (devtools/short_preview.py --raw 99 170 7)
shorts.CROP.update({
    '102': (1400, 830),             # the ship in the squall, whole hull and sail
    '103': (1000, 940),             # the ship going down
    '109': (1100, 1010),            # the tin slab under the lens
    '112': (933, 960),              # the gold scarab
})
shorts.WIDE_SHOTS = ('106 ', '108 ', '110 ', '111 ')   # the hold, the copper map, the tin routes, the cargo: whole width

# the hook band is 1080 wide: this hook needs 62 px type (the film's Short 1 used 72) so both lines keep 60 px margins
_font = shorts.font
shorts.font = lambda name, size, bold=False: _font(name, 62 if (size == 72 and bold) else size, bold)

S2 = dict(name='short2', hook=['A 3,300-YEAR-OLD SHIPWRECK', 'HELD TIN FROM CENTRAL ASIA'],
          sub='The Uluburun wreck, off southern Turkey',
          segs=[(T.w(6, 'Off the south') - 0.25, T.pe(6) + 0.45),          # the ship goes down (shots 102, 103)
                (T.ps(8) - 0.25, T.w(8, 'Melt') - 0.3),                    # ten tons of copper, a ton of tin (106)
                (T.ps(9) - 0.25, T.pe(9) + 0.5),                           # tin was rare, traced to Central Asia (108-110)
                (T.ps(10) - 0.25, T.w(10, 'One count') - 0.3)],            # glass, ebony, ivory, Nefertiti's scarab (111, 112)
          last_part=10, title='This shipwreck carried tin from Central Asia', cover=1.6, dissolve=0.5, push=0.04)
shorts.SHORTS = [S2]


def _draw(t):
    ink2.BOIL = int(round(t * FPS)) // 2
    fr = np.asarray(ink2.to_image(myth.frame_at(t)).convert('RGB'), dtype=np.uint8)
    return fr


_POOL = None


def frames(path, t0, dur):
    """film frames from t0 for dur seconds, drawn by the film's own code (stands in for reading film.mp4)"""
    n = int(round(dur * FPS))
    ts = [t0 + j / FPS for j in range(n)]
    yield from _POOL.imap(_draw, ts, chunksize=4)


shorts.frames = frames

if __name__ == '__main__':
    _POOL = Pool(max(1, os.cpu_count()))
    info = shorts.make(S2)
    print(info)
    import json
    json.dump([info], open(os.path.join(OUT, 'short2.json'), 'w'), indent=1)
