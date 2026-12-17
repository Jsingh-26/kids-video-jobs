"""Text for Kokoro George: the script parts with the Gemini respellings put back to plain names, then the
pronunciation fixes (misaki markup [word](/IPA/)). FIX is filled from the names check (kokoro-names.txt)."""
import re, glob, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
PLAIN = {'Slaypnir': 'Sleipnir', 'Voluspah': 'Voluspa', 'Thock': 'Thokk', 'Siggin': 'Sigyn', 'Teer': 'Tyr',
         'Nagulfar': 'Naglfar', 'Hrim': 'Hrym', 'Meemir': 'Mimir', 'Igdrasil': 'Yggdrasil', 'Frayr': 'Freyr',
         'Veedar': 'Vidar', 'Vahli': 'Vali', 'Vafthroodnir': 'Vafthrudnir', 'Leef': 'Lif',
         'Leefthrahsir': 'Lifthrasir', 'Howksboke': 'Hauksbok'}
FIX = {}      # plain name -> IPA (British misaki phoneme set), applied to the name and its possessive


def n_parts():
    return len(glob.glob(os.path.join(ROOT, 'scripts', 'myths-ragnarok-p*.txt')))


def plain(k):
    t = open(os.path.join(ROOT, 'scripts', f'myths-ragnarok-p{k}.txt'), encoding='utf-8').read().strip()
    for a, b in PLAIN.items():
        t = re.sub(rf"\b{a}\b", b, t)
    return t


def marked(k):
    t = plain(k)
    for name, ipa in FIX.items():
        t = re.sub(rf"\b{name}'s\b", f"[{name}'s](/{ipa}z/)", t)
        t = re.sub(rf"\b{name}\b(?!'s)(?![^\[]*\])", f"[{name}](/{ipa}/)", t)
    return t
