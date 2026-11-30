# The Last Journey to Maghar (Wisdom Tales): render source

The approved film is made from this readable source, with no copy of the MP4 kept anywhere else.

1. **Start Kaggle render** (film `wisdom-maghar`, parts `1`): `kaggle/wisdom-maghar/make_notebook.py` builds
   `wisdom-maghar-part1.ipynb` from `src/` and the workflow pushes it to Kaggle (CPU, about 2 hours).
   `src/kmain.py` draws all 4793 frames (1920x1080, 24 fps) and writes `wisdom-maghar.mp4` (picture only),
   `cover.jpg` and `wisdom-maghar.en.srt`.
2. **Upload to YouTube** (video `wisdom-maghar`): downloads the Kaggle output, `build.sh` makes the approved
   sound mix (`mix.py`, from `audio/wisdom-maghar.wav` and the two Kevin MacLeod tracks in `music/`) and puts it
   on the picture. A Check only run also has Gemini watch the finished film (`review/prompt.txt`) and saves
   its notes in `reviews/wisdom-maghar-final.txt`.

`src/film_mg.py` is `film_head.py` and `film_scenes.py` from the film's workspace joined into one file
(tree and group positions fixed Nov 30, 2026). Fonts: Kalam (SIL OFL), downloaded by the notebook and checked
by sha256. Okayed by Jaspreet for Sat Dec 12, 2026, 6:30 PM IST.
