"""Ask Gemini about one or more public YouTube videos (it watches and listens). Standard library only.

    python3 tools/gemini_youtube.py "<url> <url>" prompt.txt out.txt

Key: GEMINI_API_KEY. Models: GEMINI_MODELS (blank = gemini_chain's free Flash list).
Each URL is asked separately with the same prompt; answers are written one after another.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from gemini_chain import generate, model_list

urls, prompt_path, out_path = sys.argv[1].split(), sys.argv[2], sys.argv[3]
prompt = open(prompt_path, encoding="utf-8").read()
models = model_list(os.environ.get("GEMINI_MODELS", "").strip() or None)
parts_out, failed = [], 0
for url in urls:
    body = {"contents": [{"parts": [{"fileData": {"fileUri": url, "mimeType": "video/*"}},
                                     {"text": prompt}]}]}
    text, model, reason = generate(body, models)
    if text is None:
        failed += 1
        parts_out.append(f"## {url}\nFAILED: {reason}\n")
    else:
        parts_out.append(f"## {url}\nModel: {model}\n\n{text}\n")
os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
open(out_path, "w", encoding="utf-8").write("\n".join(parts_out))
print(open(out_path).read())
sys.exit(1 if failed == len(urls) else 0)
