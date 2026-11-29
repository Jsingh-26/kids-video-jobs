# kids-video-jobs

Build jobs for the kids' YouTube channels. Nothing here holds keys; secrets live only in the
repository settings.

- **Narration** (`.github/workflows/narration.yml`): reads a text file from `scripts/` aloud with
  Gemini TTS (voice Sulafat by default) and commits `audio/<name>.wav`. Secret: `AISTUDIO_API_KEY`.
- **Transcription check** (`.github/workflows/transcribe.yml`): transcribes a WAV in `audio/` to
  `audio/<name>.transcript.txt`, or with `script_path` gives per-paragraph start and end times in
  `audio/<name>.timings.jsonl`. Secret: `AISTUDIO_API_KEY`.
- **Music** (`.github/workflows/music.yml`): makes music with Suno through kie.ai (V6 by default),
  waits for it and commits `music/<name>-1.mp3`, `-2.mp3` and `music/<name>.json`. Each run spends
  kie.ai credits. Secret: `KIE_API_KEY`, from the API Key page of your kie.ai account.
- **Kaggle GPU renders**:
  - `Kaggle render - start` (`kaggle-start.yml`): give it kernel scripts in this repo, separated by
    spaces. Each runs as the private Kaggle notebook `kids-<file name>` on GPU (T4), at most two at
    a time; the rest wait in `jobs/`.
  - `Kaggle render - watch` (`kaggle-watch.yml`): every 20 minutes while jobs are waiting or
    running, downloads finished notebooks' output to branch `renders/<job>` (mp4 files over 90 MB
    are split into parts) and starts waiting jobs. It turns itself off when nothing is left.
  - Get results here with `bash tools/fetch_render.sh <job> <dest>`, which rejoins split parts.
  - A kernel only has to leave its results in `/kaggle/working`. `kaggle/test_kernel.py` is a
    one-minute GPU test.
  - Secret: `KAGGLE_KEY`, a Kaggle API token from kaggle.com > Settings > API > Create New Token
    (the key from kaggle.json, or the newer token). Kaggle username is set to `jsingh2602`.
