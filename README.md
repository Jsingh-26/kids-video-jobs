# kids-video-jobs

Build jobs for the kids' YouTube channels. Nothing here holds keys; secrets live only in the
repository settings.

- **Narration** (`.github/workflows/narration.yml`): reads a text file from `scripts/` aloud with
  Gemini TTS (voice Sulafat by default) and commits `audio/<name>.wav`. Secret: `AISTUDIO_API_KEY`.
  Engine `kokoro` uses the free Kokoro-82M voice instead (Apache 2.0, no key, no daily limit); `auto` tries
  Gemini first and falls back to Kokoro only if Gemini fails (for example its 10-a-day free quota).
- **Transcription check** (`.github/workflows/transcribe.yml`): transcribes a WAV in `audio/` to
  `audio/<name>.transcript.txt`, or with `script_path` gives per-paragraph start and end times in
  `audio/<name>.timings.jsonl`. Secret: `AISTUDIO_API_KEY`.
- **Music** (`.github/workflows/music.yml`): makes music with Suno through kie.ai (V6 by default),
  waits for it and commits `music/<name>-1.mp3`, `-2.mp3` and `music/<name>.json`. Each run spends
  kie.ai credits. Secret: `KIE_API_KEY`, from the API Key page of your kie.ai account.
- **Kaggle GPU renders**:
  - `Start Kaggle render` and `Upload to YouTube` need nothing typed; the `default:` of the `film` input (kaggle-render.yml) and of the `video` input (youtube-upload.yml) names the film, and the run title shows it.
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
- **Kaggle image test** (`.github/workflows/image-test.yml`): press Run workflow, nothing to type.
  Runs `kaggle/glow_image_test.py` on Kaggle's free GPU: two open models with commercial-use
  licences (Z-Image-Turbo, FLUX.2 klein 4B) draw one concept picture, two seeds each. The watcher
  brings the PNGs and `image-test.json` (timings, GPU minutes) to branch `renders/glow-image-test`.
- **Upload to YouTube** (`.github/workflows/youtube-upload.yml`): press Run workflow after the video
  and its details are approved in chat. Nothing to type: it uses the `default:` of the `video` input
  (or a name you type); it reads `uploads/<name>.yml`
  (template: `uploads/_example.yml`), gets the video from the Kaggle notebooks named there (and
  runs the film's build script if there is one) or from a branch of this repo (`video.repo_branch`
  and `video.repo_path`, for films finished outside Kaggle), checks the file and details, and uploads to
  Glow Films with title, description, tags, privacy or scheduled time, Made for kids, the altered or
  synthetic content answer, playlist, thumbnail and captions. Tick **Check only** to do everything except the upload. After an upload,
  `uploads/<name>.result.json` holds the link and stops a second upload of the same video. The video
  is never stored as a download on the run. The playlist can be given by ID (`playlist_id`) or by
  title (`playlist_name`). Secrets: `KAGGLE_KEY`, `YT_CLIENT_ID`,
  `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
  - A build script (`video.build`) gets `PARTS`, the notebooks' download folders in order, and must
    write the finished film to `OUT`. It can use ffmpeg, Python, numpy and Pillow, and files
    committed next to it (titles, fonts, the sound mix).
  - **Altered or synthetic content** (YouTube's AI-use question): every film is sent as **No** unless its
    `uploads/<name>.yml` has the line `contains_synthetic_media: true`, which sends **Yes**
    (`status.containsSyntheticMedia`). Leaving the line out, or `false`, keeps No, so films already queued
    don't change. Only a bare `true` or `false` is taken; anything else stops the run before upload. The
    answer is set at upload only; YouTube doesn't return it when read back, so the run keeps the value the
    upload echoed in `uploads/<name>.result.json` (`altered_or_synthetic`). For a video already uploaded or
    scheduled, change it in YouTube Studio (the video's Details, Altered content).
  - Each upload uses 1 unit of YouTube's separate 100-a-day upload quota, plus about 200 of the
    10,000 daily API units (thumbnail, playlist, captions) of the Glow Films Google Cloud project.

- **Change YouTube dates** (`.github/workflows/youtube-dates.yml`, `tools/youtube_dates.py`): moves a
  scheduled or held Glow Films video to a new time, or holds it (Private, no date), with the Upload button's key.
  Dry run unless **really change** is ticked. One video a line, or `;;` between videos:
  `VIDEO_ID | title part | present date or held | new date or hold`, dates in IST like `2027-01-08 18:30`.
  Any mismatch and nothing is changed. It can't delete, upload or publish now. If a video's altered-content
  answer was changed in Studio, correct `contains_synthetic_media` and `altered_or_synthetic` in its `uploads/`
  files first, because the tool sends the answer it finds there.
  Its **cover** field puts our own cover on one Short that is already on YouTube and changes nothing else
  (`tools/youtube_cover.py`): `VIDEO_ID | title part | uploads/covers/NAME.jpg`, upright 9:16, 2 MB at most, only
  for a video uploaded from here; dry run unless **really change** is ticked.

- **60 fps** (`tools/rife60.py`): RIFE 4.25 (MIT, free) makes 60 fps from 30 fps, as an MP4 or on a
  folder of frames rendered on even 60 fps numbers. Camera cuts are held, never morphed; the report lists
  the fastest-moving frames to check for smearing.
- **Free CC0 assets** (`tools/cc0_assets.py`, `tools/blender_cc0.py`): Poly Haven HDRIs, textures and
  models and ambientCG materials, downloaded on the build machine (never committed), credited in
  CREDITS. In toon films, HDRIs light the scene while the camera keeps the film's own sky.

## YouTube upload: one-time setup

The button uploads to three channels, each with its own key: **Glow Films** (secrets `YT_CLIENT_ID`,
`YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`), **Myths in Ink** (secrets `YT_MYTHS_CLIENT_ID`,
`YT_MYTHS_CLIENT_SECRET`, `YT_MYTHS_REFRESH_TOKEN`) and **AI Workflows Academy** (secrets `YT_AIWA_CLIENT_ID`,
`YT_AIWA_CLIENT_SECRET`, `YT_AIWA_REFRESH_TOKEN`). A film's `channel_id` in `uploads/<name>.yml` picks the
channel, and the line is required (a file without it stops); the film is sent only with that channel's key,
and only after the key reports that same channel id. AI Workflows Academy tutorials are fenced off twice
more: their files must be named `aiwa-<name>.yml` (and an `aiwa-` file must name that channel), and they are
never made for kids. All films share one queue and one press. **Check YouTube keys**
(`youtube-keys.yml`) shows whether each key works and which channel it reports; it uploads nothing.

To link Myths in Ink, do steps 2 to 4 below with `--channel myths-in-ink` at the end of the command and pick
the Myths in Ink channel when Google asks (AI Workflows Academy: `--channel ai-workflows-academy`); the Glow Films key is left as it is. The same Desktop app client
JSON works for both channels. (Google's phone sign-in with a code, which would avoid the computer, refuses
this Desktop app client: tested Dec 11, 2026, "Invalid client type".)

1. In Google Cloud console, open the project **Glow Films**, then **APIs & Services > Credentials >
   Create credentials > OAuth client ID**. Application type **Desktop app**, name it
   `GitHub upload`, **Create**, then **Download JSON** in the box that opens (Google may show the
   secret only this once).
2. On your computer, in a copy of this repo (`gh repo clone Jsingh-26/kids-video-jobs`), run
   `python3 tools/youtube_token.py <the downloaded JSON file>`.
3. Your browser opens. Pick the Google account that owns Glow Films and the Glow Films channel.
   Google shows "Google hasn't verified this app": that is your own project, so choose
   **Continue**, and allow both YouTube permissions.
4. The script checks that the key is for Glow Films and saves the three `YT_` secrets in this repo
   with `gh`. Nothing secret is shown on screen or needs pasting anywhere.

**Expiry, as seen:** the project (glow-films) was published to **In production** on Nov 30, 2026, and the
Glow Films key made that morning still worked on Dec 11, so keys from this client no longer expire after 7 days.
Rerun step 2 only if the button says a key expired or was revoked. Background: while a project is in **Testing** mode, Google makes the key expire 7 days after
step 3. When the button says the key has expired, run step 2 again (about a minute). Google's
documentation states the 7-day limit only for Testing; it doesn't say that switching the project
to In production removes it, so don't count on that.

A way round the 7 days, not yet tried: Google's help says a project made in **Personal mode**
(console.cloud.google.com/auth/overview/personal) works only for the account that made it, needs
no verification, shows no "unverified app" screen and has no 7-day expiry. An existing project
can't be switched, so it means a new project with the YouTube Data API turned on and a new
Desktop app client. Google doesn't say whether YouTube permissions are allowed there; running
step 2 with that client shows it. Switching the current project to In production instead keeps
the "unverified app" screen, counts users toward a lifetime cap of 100, and isn't documented to
end the expiry.
