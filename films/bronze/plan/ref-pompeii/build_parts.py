# Generates parts.py (voice-ready text for Kokoro: hexgrad/Kokoro-82M, lang_code 'b', voice bm_george, speed 0.9)
# from parts_plain.py. Kokoro inline pronunciation markup: [Word](/phonemes/).
# Phonemes are written in Kokoro's own (misaki, British) symbols: A = the vowel of "day", I = "eye", Q = British "oh",
# W = "ow", Y = "oy"; r is written as the turned r. Standard IPA for each is in script.md section 4a.
import re, os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from parts_plain import PARTS_PLAIN
MARK=[("Misenum","mIsˈiːnəm"),("Stabiae","stˈæbiI"),("Pomponianus","pɒmpˌQniˈɑːnəs"),("Rectina","ɹɛktˈiːnə"),
("Puteoli","pjuːtˈiːəli"),("Sarnus","sˈɑːnəs"),("Nuceria","njuːsˈɪəɹiə"),("Cumae","kjˈuːmiː"),("Strabo","stɹˈAbQ"),
("Dio","dˈIQ"),("Fiorelli","fˌiːəɹˈɛli"),("Vatia","vˈɑːtiə"),("Pompeian","pɒmpˈAən")]
def tts(t):
    for a,b in MARK: t=re.sub(r'\b'+a+r'\b','['+a+'](/'+b+'/)',t)
    return t
if __name__=="__main__":
    out=["# Lost Worlds, film 1 (Pompeii). VOICE-READY text for Kokoro (bm_george, lang_code 'b', speed 0.9).",
         "# Names carry Kokoro inline markup [Word](/phonemes/). Identical to section 4c of script.md.",
         "# Plain spellings for captions: parts_plain.py. Regenerate with build_parts.py.",
         "# (chapter_marker_or_None, text)","PARTS = ["]
    for c,x in PARTS_PLAIN:
        if c: out.append("")
        out.append("("+(('"'+c+'"') if c else "None")+', "'+tts(x).replace('"','\\"')+'"),')
    out.append("]")
    open(os.path.join(HERE,"parts.py"),"w",encoding="utf-8").write("\n".join(out)+"\n")
