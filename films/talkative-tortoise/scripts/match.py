"""Stop unless the finished film matches the approved cut: same length, and every 4th frame,
shrunk to 32x18 grey, within a small difference of ref_fingerprint.npz (made from the approved file)."""
import subprocess, sys
import numpy as np

out, ref = sys.argv[1], sys.argv[2]
want = np.load(ref)['fp'].astype(np.int16)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-vf',
                      'select=not(mod(n\\,4)),scale=32:18:flags=area,format=gray', '-vsync', '0',
                      '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
got = np.frombuffer(raw, np.uint8).reshape(-1, 18, 32).astype(np.int16)
if len(got) != len(want):
    sys.exit(f'::error::frame count differs from the approved cut ({len(got) * 4} vs {len(want) * 4} frames, roughly)')
d = np.abs(got - want).mean(axis=(1, 2))
worst = int(d.argmax())
print(f'match: mean difference {d.mean():.3f}, worst {d.max():.3f} at frame {worst * 4} (0 to 255 scale)')
if d.mean() > 1.5 or d.max() > 6:
    sys.exit('::error::the Kaggle render does not match the approved cut closely enough')
print('match: the film matches the approved cut')
