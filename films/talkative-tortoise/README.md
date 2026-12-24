# The Talkative Tortoise: finishing on GitHub

The picture is rendered on Kaggle by `kaggle/talkative-tortoise/talkative-tortoise-part1.ipynb`
(the film's drawing code, packed inside the notebook; CPU only, about 30 minutes).
`build.sh` then adds the approved sound mix and checks the result against the approved cut, so the
Upload to YouTube button never needs a copy from anywhere else.

- `mix.flac`: the approved sound (48 kHz stereo, -16 LUFS): voice, music, code-made effects.
- `ref_fingerprint.npz`: every 4th frame of the approved cut, shrunk to 32x18 grey.
- `scripts/match.py`: stops the upload if the finished film differs from the approved cut.

Upload details: `uploads/talkative-tortoise.yml`.
