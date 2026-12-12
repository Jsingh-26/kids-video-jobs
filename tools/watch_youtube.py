"""Ask Gemini (free Flash models in turn) about a public YouTube video. Standard library only.
Usage: python3 tools/watch_youtube.py <request.json> <out.txt>
request.json: {"url": "...", "question": "..."}"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from gemini_chain import generate, model_list

req = json.load(open(sys.argv[1]))
body = {"contents": [{"parts": [{"file_data": {"file_uri": req["url"]}}, {"text": req["question"]}]}]}
text, model, reason = generate(body, model_list(os.environ.get("WATCH_MODELS")))
if not text:
    print("FAILED:", reason)
    sys.exit(1)
out = f"Model: {model}\n\n{text}\n"
open(sys.argv[2], "w").write(out)
print(out)
