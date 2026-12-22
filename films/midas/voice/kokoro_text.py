"""Text for Kokoro George (film 4, King Midas): plain parts plus pronunciation fixes as misaki markup [word](/phonemes/).
Phonemes use misaki's British set (A=ei, I=ai, Q=ou, W=au). FIX is filled from the names check (review/kokoro-names.txt)."""
import re, glob, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
PLAIN = {}
FIX = {'Midas': 'mˈIdəs', 'Midases': 'mˈIdəsɪz', 'Silenus': 'sIlˈiːnəs', 'Phrygia': 'fɹˈɪʤiə', 'Phrygian': 'fɹˈɪʤiən', 'Phrygians': 'fɹˈɪʤiənz',
       'Tmolus': 'təmˈQləs', 'Dionysus': 'dˌIənˈIsəs', 'Ovid': 'ˈɒvɪd', 'Xenophon': 'zˈɛnəfən', 'Marygold': 'mˈaɹɪɡQld', 'Santal': 'sʌntˈɑːl',
       'goethite': 'ɡˈɜːtIt', 'Arrian': 'ˈaɹiən', 'Aristobulus': 'ˌaɹɪstˈɒbjʊləs', 'Aristophanes': 'ˌaɹɪstˈɒfəniːz', 'Sargon': 'sˈɑːɡɒn',
       'Gordius': 'ɡˈɔːdiəs', 'Gordion': 'ɡˈɔːdiən', 'Gordian': 'ɡˈɔːdiən', 'Mita': 'mˈiːtə', 'Sardis': 'sˈɑːdɪs', 'Ankara': 'ˈaŋkəɹə', 'cornel': 'kˈɔːnəl',
       'Pactolus': 'paktˈQləs', 'Herodotus': 'həɹˈɒdətəs'}


def n_parts():
    return len(glob.glob(os.path.join(ROOT, 'scripts', 'myths-midas-p*.txt')))


def plain(k):
    t = open(os.path.join(ROOT, 'scripts', f'myths-midas-p{k}.txt'), encoding='utf-8').read().strip()
    for a, b in PLAIN.items():
        t = re.sub(rf"\b{a}\b", b, t)
    return t


def marked(k):
    t = plain(k)
    for name, ipa in FIX.items():
        t = re.sub(rf"\b{name}'s\b", f"[{name}'s](/{ipa}z/)", t)
        t = re.sub(rf"\b{name}\b(?!'s)(?![^\[]*\])", f"[{name}](/{ipa}/)", t)
    return t
