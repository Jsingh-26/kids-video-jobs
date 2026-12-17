"""Text for Kokoro George, Lost Worlds film 1 (Pompeii). scripts/lw-pompeii-pN.txt = plain words (captions, word
alignment); voice/parts_voice.json = the same parts with Kokoro markup [Word](/IPA/) from the script (script.md 4c).
FIX adds any further fixes found by the names check (review/kokoro-names.txt)."""
import re, glob, os, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
VOICE = json.load(open(os.path.join(os.path.dirname(__file__), 'parts_voice.json'), encoding='utf-8'))
FIX = {}


def n_parts():
    return len(glob.glob(os.path.join(ROOT, 'scripts', 'lw-pompeii-p*.txt')))


def plain(k):
    return open(os.path.join(ROOT, 'scripts', f'lw-pompeii-p{k}.txt'), encoding='utf-8').read().strip()


def marked(k):
    t = VOICE[k - 1]
    for name, ipa in FIX.items():
        t = re.sub(rf"\b{name}'s\b", f"[{name}'s](/{ipa}z/)", t)
        t = re.sub(rf"(?<!\[)\b{name}\b(?!'s)(?![^\[]*\])", f"[{name}](/{ipa}/)", t)
    return t
