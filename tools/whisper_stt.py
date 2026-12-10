"""Free speech-to-text with open-source Whisper (faster-whisper) on the runner. No API, no quota.

    from whisper_stt import words, paragraphs, line_timings
    ws = words("audio/x.wav")            # [(word, start, end), ...]
    text = paragraphs(ws)                # one paragraph per pause longer than half a second
    rows = line_timings(ws, script_text) # [{"line": 1, "start": 0.4, "end": 6.1}, ...]

Needs: pip install faster-whisper, and ffmpeg. Model from WHISPER_MODEL (default small.en; use "small" or
"medium" for Hindi or Punjabi, and set STT_LANG, e.g. hi).
"""
import difflib, os, re


def words(path):
    from faster_whisper import WhisperModel
    name = os.environ.get("WHISPER_MODEL", "small.en")
    lang = "en" if name.endswith(".en") else (os.environ.get("STT_LANG") or None)
    model = WhisperModel(name, device="cpu", compute_type="int8")
    # Decode with ffmpeg ourselves: faster-whisper's own decoder breaks with newer PyAV releases.
    import numpy as np, subprocess
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, dtype=np.float32)
    segs, _ = model.transcribe(audio, language=lang, word_timestamps=True, beam_size=5,
                               condition_on_previous_text=False)
    out = []
    for s in segs:
        for w in s.words or []:
            if w.word.strip():
                out.append((w.word.strip(), round(w.start, 2), round(w.end, 2)))
    return out


def words_chunked(path, max_len=22.0):
    """Like words(), but cuts the audio at pauses into pieces under max_len seconds and transcribes each one.
    Whisper sometimes drops a whole stretch of a long file (it heard it, then skipped ahead); short pieces don't."""
    from faster_whisper import WhisperModel
    import numpy as np, subprocess
    name = os.environ.get("WHISPER_MODEL", "small.en")
    lang = "en" if name.endswith(".en") else (os.environ.get("STT_LANG") or None)
    model = WhisperModel(name, device="cpu", compute_type="int8")
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, dtype=np.float32)
    sr, hop = 16000, 800
    e = np.array([np.sqrt((audio[k:k + hop] ** 2).mean()) for k in range(0, len(audio), hop)])
    quiet = e < 0.01
    cuts, start = [0], 0
    k = 0
    while k < len(e):
        if quiet[k]:
            j = k
            while j < len(e) and quiet[j]:
                j += 1
            if j - k >= 6 and (k - start) * hop / sr > 6.0:      # a pause of 0.3 s or more, after 6 s of speech
                mid = (k + j) // 2
                cuts.append(mid); start = mid
            k = j
        else:
            if (k - start) * hop / sr > max_len:                 # no pause found: cut anyway
                cuts.append(k); start = k
            k += 1
    cuts.append(len(e))
    out = []
    for a, b in zip(cuts, cuts[1:]):
        t0 = a * hop / sr
        segs, _ = model.transcribe(audio[a * hop:b * hop], language=lang, word_timestamps=True, beam_size=5,
                                   condition_on_previous_text=False)
        for s_ in segs:
            for w in s_.words or []:
                if w.word.strip():
                    out.append((w.word.strip(), round(t0 + w.start, 2), round(t0 + w.end, 2)))
    return out


def paragraphs(ws, gap=0.5):
    paras, cur, last = [], [], None
    for w, s, e in ws:
        if cur and last is not None and s - last > gap:
            paras.append(" ".join(cur))
            cur = []
        cur.append(w)
        last = e
    if cur:
        paras.append(" ".join(cur))
    return "\n\n".join(paras)


def _norm(t):
    return re.sub(r"[^\w']", "", t.lower(), flags=re.UNICODE).strip("'")


def align(ws, script_paras):
    """For each script paragraph, the (first, last) index into ws of words that match, or None."""
    toks = [(n, i) for i, p in enumerate(script_paras) for n in map(_norm, p.split()) if n]
    wn = [_norm(w) for w, _, _ in ws]
    sm = difflib.SequenceMatcher(None, [t for t, _ in toks], wn, autojunk=False)
    span = [None] * len(script_paras)
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            i, j = toks[a + k][1], b + k
            span[i] = (j, j) if span[i] is None else (min(span[i][0], j), max(span[i][1], j))
    return span


def line_timings(ws, script_text):
    paras = [p.strip() for p in script_text.split("\n\n") if p.strip()]
    span = align(ws, paras)
    rows = []
    for i, sp in enumerate(span):
        if sp:
            rows.append({"line": i + 1, "start": ws[sp[0]][1], "end": ws[sp[1]][2]})
        else:  # nothing heard for this paragraph: place it between its neighbours
            prev_end = rows[-1]["end"] if rows else 0.0
            nxt = next((ws[s[0]][1] for s in span[i + 1:] if s), prev_end)
            rows.append({"line": i + 1, "start": prev_end, "end": max(prev_end, nxt), "unheard": True})
    return rows
