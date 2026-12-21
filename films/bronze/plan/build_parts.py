# Generates parts.py (voice-ready text for Kokoro: hexgrad/Kokoro-82M, lang_code 'b', voice bm_george, speed 0.85)
# from parts_plain.py. Kokoro inline pronunciation markup: [Word](/phonemes/).
# Phonemes are written in Kokoro's own (misaki, British) symbols: A = the vowel of "day", I = "eye", Q = British "oh",
# W = "ow", Y = "oy"; ʤ = the j of "jam", ʧ = the ch of "chin"; r is written as the turned r. Standard IPA for each is
# in script.md section 4a. Names not spoken in this cut keep their rule so a re-edit stays safe.
import re, os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from parts_plain import PARTS_PLAIN
PRE=[("de Rougé","[de](/də/) [Rougé](/ɹuːʒˈA/)")]
MARK=[("Medinet","mˈɛdɪnɛt"),("Habu","hˈɑːbuː"),("Ramesses","ɹˈæməsiːz"),("Merneptah","mˈɜːnɛptɑː"),
("Peleset","pˈɛləsɛt"),("Thekel","θˈɛkəl"),("Tjeker","ʧˈɛkə"),("Shekelesh","ʃˈɛkəlɛʃ"),("Denyen","dˈɛnjən"),
("Weshesh","wˈɛʃɛʃ"),("Sherden","ʃˈɜːdən"),("Lukka","lˈʊkə"),("Ekwesh","ˈɛkwɛʃ"),("Teresh","tˈɛɹɛʃ"),
("Hattusa","hætˈuːsə"),("Suppiluliuma","sˌʊpɪlˌuːliˈuːmə"),("Ugarit","ˈuːɡəɹɪt"),("Ammurapi","ˌæmʊɹˈɑːpi"),
("Alashiya","ˌæləʃˈiːə"),("Pylos","pˈIlɒs"),("Mycenae","mIsˈiːniː"),("Mycenaean","mˌIsɪnˈiːən"),("Tiryns","tˈɪɹɪnz"),
("Midea","mɪdˈiːə"),("Uluburun","ˌuːluːbʊɹˈʊn"),("Ashkelon","ˈæʃkəlɒn"),("Carchemish","kˈɑːkəmɪʃ"),
("Amurru","əmˈʊɹuː"),("Hatti","hˈæti"),("Gordion","ɡˈɔːdiən"),("Kaska","kˈæskə"),("Linear","lˈɪniə"),
("Kadesh","kˈAdɛʃ"),("Nefertiti","nˌɛfətˈiːti"),("Djahy","ʤˈɑːhi"),("Kheta","kˈɛtə"),("Kode","kˈQdi"),
("Arvad","ˈɑːvæd"),("Alasa","ˈæləsə"),("Byblos","bˈɪblɒs"),("Euphrates","juːfɹˈAtiːz"),("Millek","mˈɪlɛk"),
("Nur","nˈʊə"),("Canaan","kˈAnən"),("Sidon","sˈIdən"),("Thebes","θˈiːbz"),("Karnak","kˈɑːnæk")]
def tts(t):
    for a,b in PRE: t=t.replace(a,b)
    for a,b in MARK: t=re.sub(r'(?<!\[)\b'+a+r'\b(?!\])','['+a+'](/'+b+'/)',t)
    return t
if __name__=="__main__":
    out=["# Lost Worlds, film 2 (The Bronze Age Collapse). VOICE-READY text for Kokoro (bm_george, lang_code 'b', speed 0.85).",
         "# Names carry Kokoro inline markup [Word](/phonemes/). Identical to section 4c of script.md.",
         "# Plain spellings for captions: parts_plain.py. Regenerate with build_parts.py.",
         "# (chapter_marker_or_None, text)","PARTS = ["]
    for c,x in PARTS_PLAIN:
        if c: out.append("")
        out.append("("+(('"'+c+'"') if c else "None")+', "'+tts(x).replace('"','\\"')+'"),')
    out.append("]")
    open(os.path.join(HERE,"parts.py"),"w",encoding="utf-8").write("\n".join(out)+"\n")
