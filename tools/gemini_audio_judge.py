"""Ask Gemini to listen to several audio files together and answer a prompt. Standard library only.
    python3 tools/gemini_audio_judge.py prompt.txt out.txt a.wav b.wav ...
Key: GEMINI_API_KEY. Files are sent inline (keep them short), each labelled by its file name.
"""
import base64, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from gemini_chain import generate, model_list
prompt_path, out_path, files = sys.argv[1], sys.argv[2], sys.argv[3:]
parts = []
for f in files:
    parts.append({"text": f"Take: {os.path.basename(f)}"})
    mt = "audio/mpeg" if f.endswith(".mp3") else "audio/wav"
    parts.append({"inlineData": {"mimeType": mt, "data": base64.b64encode(open(f, "rb").read()).decode()}})
parts.append({"text": open(prompt_path, encoding="utf-8").read()})
text, model, reason = generate({"contents": [{"parts": parts}]}, model_list(None))
out = f"Model: {model}\n\n{text}" if text else f"FAILED: {reason}"
open(out_path, "w", encoding="utf-8").write(out); print(out)
sys.exit(0 if text else 1)
