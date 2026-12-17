"""Text for Kokoro George: the script parts with the Gemini respellings put back to plain names, then the
pronunciation fixes (misaki markup [word](/IPA/)). FIX is filled from the names check (kokoro-names.txt)."""
import re, glob, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
PLAIN = {'Slaypnir': 'Sleipnir', 'Voluspah': 'Voluspa', 'Thock': 'Thokk', 'Siggin': 'Sigyn', 'Teer': 'Tyr',
         'Nagulfar': 'Naglfar', 'Hrim': 'Hrym', 'Meemir': 'Mimir', 'Igdrasil': 'Yggdrasil', 'Frayr': 'Freyr',
         'Veedar': 'Vidar', 'Vahli': 'Vali', 'Vafthroodnir': 'Vafthrudnir', 'Leef': 'Lif',
         'Leefthrahsir': 'Lifthrasir', 'Howksboke': 'Hauksbok'}
# plain name -> phonemes in misaki's British set (A=ei, I=ai, Q=ou, W=au), from the Dec 17 names check;
# only names George got wrong. Sleipnir, Balder (British BAWL-duh), Fenrir, Tyr, Odin, Loki, Heimdall are already right.
FIX = {'Hrym': 'hɹˈɪm', 'Lifthrasir': 'lˈiːfθɹɑːsˌiə', 'Lif': 'lˈiːf', 'Mimir': 'mˈiːmiə', 'Regius': 'ɹˈiːʤiəs',
       'Sigyn': 'sˈɪɡɪn', 'Vafthrudnir': 'vˈafθɹuːdnˌiə', 'Vidar': 'vˈiːdɑː', 'Voluspa': 'vˈɒluːspɑː',
       'Hauksbok': 'hˈWksbQk'}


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
