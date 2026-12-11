# AI Workflows Academy, video 1: One Click PowerPoint Deck

Fully drawn in code (Python, Pillow) from `render/`: the timeline is `render/assets/beats.json` (56 beats, narration
and scene for each), the voice is `render/assets/voice/` (Kokoro af_heart, speed 0.86), music in `render/assets/music/`.
`render.sh` draws the 10:01 film on the Actions runner (Upload button, `uploads/aiwa-one-click-powerpoint-deck.yml`).
`python3 render/shorts.py s1|s2|s3 out.mp4` makes the three vertical Shorts; `python3 render/thumb.py out.jpg` the
thumbnail. The demo kit (Apps Script files, sample data) is the free template; the deck slides in
`render/assets/slides/` were rendered from it with PptxGenJS 3.12.0 + LibreOffice. Credits: CREDITS.md.

## Links to other videos (Dec 11)
- Follows the plan doc's Link plan cell for video 1: b36 (deck downloads) says the same button makes Word, Excel and
  PDF in the next video, with an amber pill (params.hook in beats.json); b55 says "stay subscribed" and "Next video, on
  January first: Word, Excel and PDF in One Click". The right half of the last 20 s is empty for the end screen
  (Subscribe + series playlist until video 2 is live).
- Description has UP NEXT and the series playlist "Office Files From Your Sheets" (created at upload).
- Packaging tips (Dec 11, his "Do both"): thumbnail shows the finished deck with "MONDAY DECK, DONE." (thumb.py; the
  old "SHEET TO DECK" one is thumb_v1.py, option B); b01 ends with the promise after the deck is shown; b04 says the
  free template comes at the end.
