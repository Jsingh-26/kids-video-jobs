"""YouTube package for Myths in Ink film 3 (Osiris), written from the finished build.

    python3 films/osiris/package.py OUT_DIR

Reads OUT_DIR/chapters.txt (finish.py) and the music the mix used, and writes OUT_DIR/description.txt (the film),
OUT_DIR/shorts-descriptions.txt, OUT_DIR/tags.txt and OUT_DIR/CREDITS.md. The narration credit comes from
audio/osiris/model.txt and the voice named in .github/workflows/narration-osiris.yml.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
OUT = sys.argv[1]

TITLE = "Isis and Osiris: The Whole Story of Egypt's Greatest Myth"
MUSIC = [x.strip()[3:] for x in open(os.path.join(OUT, 'music-used.txt')) if x.strip()]   # finish.py writes the pieces it used


def music_title(slug):
    src = open(os.path.join(ROOT, 'music', f'km-{slug}.source.txt')).read()
    return re.search(r'^Title: (.+)$', src, re.M).group(1).strip()


def music_short():
    return ['; '.join(f'"{music_title(s)}"' for s in MUSIC) + ' by Kevin MacLeod (incompetech.com)',
            'Licensed under Creative Commons: By Attribution 4.0 License', 'http://creativecommons.org/licenses/by/4.0/']


def music_lines():
    out = []
    for s in MUSIC:
        out += [f'"{music_title(s)}" Kevin MacLeod (incompetech.com)',
                'Licensed under Creative Commons: By Attribution 4.0 License',
                'http://creativecommons.org/licenses/by/4.0/', '']
    return out


def voice_credit():
    """films/osiris/voice-credit.txt wins (set it if the narration moves to another service); otherwise the
    Gemini voice named in the narration workflow."""
    own = os.path.join(HERE, 'voice-credit.txt')
    return ('Narration: a synthetic voice (Kokoro-82M, open-source text-to-speech, voice "George"), reading a script '
            'written and fact-checked for this film.')
    if os.path.exists(own):
        return open(own).read().strip()
    wf = open(os.path.join(ROOT, '.github', 'workflows', 'narration-osiris.yml')).read()
    voice = re.search(r'TTS_VOICE:\s*"?([A-Za-z]+)', wf)
    return (f'Narration: a synthetic voice (Google Gemini text-to-speech, voice "{voice.group(1) if voice else "?"}"), '
            'reading a script written and fact-checked for this film.')


chapters = open(os.path.join(OUT, 'chapters.txt')).read().strip()
assert chapters.startswith('0:00'), 'the first chapter must start at 0:00'

description = f"""The Egyptian myth of Osiris, Isis, Set and Horus, told whole and in order: the death at the banquet, the search, the child in the marsh, the eighty-year trial and the judgement of the dead.
And the question at its centre: the Egyptian spells hurry past the blow, so where did the banquet, the chest and the nails come from, and why is the only full telling by a Greek?

This film draws on the Pyramid Texts, the Great Hymn to Osiris, the Contendings of Horus and Set, the Book of the Dead, Herodotus and Plutarch, and at every point a small label in the corner tells you which of them is speaking. Each teller leaves something out, and never the same thing.

CHAPTERS
{chapters}

SOURCES (quoted in these public-domain translations)
Plutarch, On Isis and Osiris (De Iside et Osiride), c. 100 CE, chapters 12-20. Translated by Frank Cole Babbitt, Loeb Classical Library, Moralia vol. V (1936).
https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Plutarch/Moralia/Isis_and_Osiris*/A.html
https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Plutarch/Moralia/Isis_and_Osiris*/B.html
Pyramid Texts (pyramid of Unas and later, from c. 2350 BCE), §§575-582, 956-960, 1255-1256; and the Shabaka Stone (British Museum EA 498, c. 710 BCE). Translated by James Henry Breasted, Development of Religion and Thought in Ancient Egypt (1912), Lecture I.
https://www.sacred-texts.com/egy/rtae/rtae05.htm
https://archive.org/details/developmentofrel00breauoft
Great Hymn to Osiris, stela of Amenmose (Louvre C 286), c. 1400 BCE. Translated by E. A. Wallis Budge, Legends of the Gods (1912).
https://sacred-texts.com/egy/leg/leg22.htm
https://www.gutenberg.org/cache/epub/9411/pg9411.html
Book of the Dead, Papyrus of Ani (British Museum EA 10470), c. 1250 BCE. Translated by E. A. Wallis Budge, The Papyrus of Ani (1895; 1913 edition).
https://www.africa.upenn.edu/Books/Papyrus_Ani.html
https://archive.org/details/papyrusanireprod02budg
Herodotus, Histories 2.156 and 2.170-171, c. 430 BCE. Translated by G. C. Macaulay (1890).
https://lexundria.com/hdt/2.170/mcly
https://lexundria.com/hdt/2.171/mcly
The Contendings of Horus and Seth, Papyrus Chester Beatty I (Chester Beatty Library, Dublin), c. 1147 BCE: retold in our own words, not quoted.
Also used, not quoted: Diodorus Siculus 1.21; the Metternich Stela (Metropolitan Museum of Art 50.85); the stela of Ikhernofret (Berlin).

FURTHER READING
Geraldine Pinch, Egyptian Mythology: A Guide to the Gods, Goddesses, and Traditions of Ancient Egypt (2002).
J. Gwyn Griffiths, Plutarch's De Iside et Osiride (1970) and The Conflict of Horus and Seth (1960).
Jan Assmann, Death and Salvation in Ancient Egypt (2005); The Search for God in Ancient Egypt (2001).
George Hart, The Routledge Dictionary of Egyptian Gods and Goddesses (2nd ed., 2005).
Herman te Velde, Seth, God of Confusion (1967).
Miriam Lichtheim, Ancient Egyptian Literature, vols. I-II.

A note on certainty: Egyptian spells do say that Set felled Osiris, or that he drowned, but they pass over it in a line and never describe how it was done. The idea that they avoided writing it because writing made things real and lasting is one explanation scholars give, not a fact. No surviving Egyptian text has the banquet, the chest or Byblos; Plutarch's own sources are unknown. The number of pieces varies by source. The closing of Philae in the 530s is the traditional date, from Procopius. If you can correct anything here, please tell us in the comments.

Myths in Ink tells the great myths whole, in order, and says at each point who is telling them. Also in the series: Persephone and Hades; Ragnarok. Every picture in this film is drawn by code, stroke by stroke, in ink and wash; no AI-generated images.
{voice_credit()}

MUSIC
""" + '\n'.join(music_short()).rstrip() + '\n'

assert len(description) <= 5000, f'description is {len(description)} characters; YouTube allows 5,000'
open(os.path.join(OUT, 'description.txt'), 'w').write(description)

SHORTS = [
    ("Why Does This Egyptian Baby God Look Like He's Saying Shh?",
     'Isis hid her baby son Horus in the papyrus marshes of the Nile Delta. Herodotus was shown Chemmis, an island near '
     'Buto said to float, where the child was hidden, and noted drily that it never moved. In Egypt, a finger to the mouth '
     'marked a child. To some Greeks and Romans it meant hush, and Harpocrates, Horus the Child, became a god of silence. '
     f'From our film "{TITLE}". Sources: Herodotus, Histories 2.156; Plutarch, On Isis and Osiris 68; '
     'the Great Hymn to Osiris (tr. Budge, 1912). '
     '#Osiris #EgyptianMythology #MythsInInk'),
    ("Egypt's Gods Spent 80 Years in Court, Then Raced Stone Boats",
     'In the Contendings of Horus and Set, an Egyptian papyrus from about 1147 BCE, the gods hear a lawsuit over who '
     'should be king, and when the story opens it is already eighty years old. Next comes a boat race in ships of stone: '
     'Horus plasters a cedar boat to look like stone, Set carves the top off a mountain, and it sinks in front of all the gods. '
     f'From our film "{TITLE}". Source: Papyrus Chester Beatty I (the Contendings of Horus and Set). '
     '#Horus #EgyptianMythology #MythsInInk'),
]
tail = '\n\nMusic: ' + '; '.join(f'"{music_title(s)}" Kevin MacLeod (incompetech.com)' for s in MUSIC) + \
    ', licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/'
with open(os.path.join(OUT, 'shorts-descriptions.txt'), 'w') as fh:
    for k, (t, d) in enumerate(SHORTS, 1):
        fh.write(f'== short{k}\nTitle: {t}\n\n{d}{tail}\n\n')

TAGS = ['osiris', 'isis and osiris', 'osiris myth', 'egyptian mythology', 'isis', 'set and horus', 'horus and set',
        'eye of horus', 'egyptian gods explained', 'weighing of the heart', 'book of the dead', 'plutarch isis and osiris',
        'ancient egypt documentary', 'mythology explained', 'myths in ink']
open(os.path.join(OUT, 'tags.txt'), 'w').write(', '.join(TAGS) + '\n')

credits = f"""# Credits: {TITLE}

Myths in Ink, film 3.

## Pictures
Every picture is drawn by code for this film (films/osiris/src in Jsingh-26/kids-video-jobs): ink strokes, washes and
paper made stroke by stroke. No AI-generated images, no stock footage, nothing reused from other Glow Films videos.

## Fonts
EB Garamond (SIL Open Font License 1.1, films/osiris/fonts/OFL-EBGaramond.txt) and Kalam (SIL Open Font License 1.1).

## Narration
{voice_credit()}

## Music (Creative Commons Attribution 4.0; the same lines go in the description)
""" + '\n'.join(music_lines()).rstrip() + """

## Texts quoted (public domain in the US and the UK)
- Plutarch, On Isis and Osiris, tr. F. C. Babbitt (Loeb, 1936; Babbitt died 1935).
- Pyramid Texts and the Shabaka Stone, tr. J. H. Breasted (1912; died 1935).
- Great Hymn to Osiris and the Papyrus of Ani, tr. E. A. W. Budge (1912, 1895; died 1934).
- Herodotus, tr. G. C. Macaulay (1890; died 1915).
Paraphrased only, not quoted: the Contendings of Horus and Seth (Gardiner 1931; Lichtheim), Diodorus Siculus.

## Scholarship consulted
Pinch (2002); Griffiths (1960, 1970); Assmann (2001, 2005); Hart (2005); te Velde (1967); Lichtheim.
"""
open(os.path.join(OUT, 'CREDITS.md'), 'w').write(credits)
