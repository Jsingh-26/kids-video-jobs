"""Ask Gemini to listen to several narrations of the same script and compare them.

python3 tools/compare_voices.py <script.txt> <out.txt> <label=audio.wav> [<label=audio.wav> ...]
Audio is converted to 64 kbps mono MP3 first so all takes fit in one request. Models come from
COMPARE_MODEL (space separated) and are asked in turn without wasting quota (see gemini_chain.py).
The API key comes from the GEMINI_API_KEY environment variable (a repository secret).
"""
import base64, json, os, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemini_chain import generate, model_list

script, out, takes = sys.argv[1], sys.argv[2], [a.split("=", 1) for a in sys.argv[3:]]
key = os.environ.get("GEMINI_API_KEY", "").strip() or sys.exit("No API key: add AISTUDIO_API_KEY.")
models = model_list(os.environ.get("COMPARE_MODEL"))
text = open(script, encoding="utf-8").read().strip()
brief = os.environ.get("COMPARE_BRIEF", "").strip()

parts = [{"text": "The script that every take below reads:\n\n" + text}]
with tempfile.TemporaryDirectory() as t:
    for label, path in takes:
        mp3 = os.path.join(t, label + ".mp3")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-b:a", "64k", mp3], check=True)
        parts.append({"text": f"Take '{label}':"})
        parts.append({"inlineData": {"mimeType": "audio/mpeg",
                                     "data": base64.b64encode(open(mp3, "rb").read()).decode()}})
parts.append({"text": brief})
reply, used, reason = generate({"contents": [{"parts": parts}]}, models, timeout=600)
if not reply:
    sys.exit(f"No comparison: {reason}")
open(out, "w", encoding="utf-8").write(f"Model: {used}\n\n{reply}\n")
print(reply)
