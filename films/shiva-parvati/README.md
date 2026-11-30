# What Do You See? (Wisdom Tales, Shiva and Parvati)

Final render on Kaggle, sound and finish on GitHub. No finished video is kept in this repo.

1. **Start Kaggle render** with film `shiva-parvati`, parts `1`. The notebook
   `kaggle/shiva-parvati/shiva-parvati-part1.ipynb` writes the drawing code from `src/`, fetches the Kalam
   fonts from google/fonts (sha256-checked) and renders the picture (no sound), captions and thumbnail.
2. **Review a Kaggle film (Gemini watches it)** with video `shiva-parvati`: builds the film as the Upload
   button would and has Gemini watch it (`review/prompt.txt`, with the script and captions). The finished
   film and thumbnail are kept with that run for the person's review.
3. **Upload to YouTube** with video `shiva-parvati`, only after Gemini has passed it and Jaspreet okayed it.

`build.sh` mixes the sound (`mix_sp.py`): narration `audio/wisdom-shiva-parvati.wav`, music
`music/km-ishikari-lore.mp3.part*` (Kevin MacLeod, CC BY 4.0), effects from branch `sfx/shiva-parvati` (CC0 / public domain; four picks listed in build.sh).
Timing is in `src/times.json` (made from the narration's word timings; each pause opens in real silence).

After editing anything in `src/`, run `python3 films/shiva-parvati/make_notebook.py` from the repo root and
commit the notebook with it.
