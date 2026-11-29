# kids-video-jobs

Build jobs for the kids' YouTube channels.

- **Narration** (`.github/workflows/narration.yml`): reads a text file from `scripts/` aloud with Gemini TTS (voice Sulafat by default) and commits `audio/<name>.wav`. Needs the repository secret `AISTUDIO_API_KEY`.

Nothing here holds keys. Secrets live only in the repository settings.
