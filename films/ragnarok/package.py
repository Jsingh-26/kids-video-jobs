"""YouTube package for Myths in Ink film 2 (Ragnarok), written from the finished build.

    python3 films/ragnarok/package.py OUT_DIR

Reads OUT_DIR/chapters.txt (finish.py) and the music the mix used, and writes OUT_DIR/description.txt (the film),
OUT_DIR/shorts-descriptions.txt, OUT_DIR/tags.txt and OUT_DIR/CREDITS.md. The narration credit comes from
audio/ragnarok/model.txt and the voice named in .github/workflows/narration-ragnarok.yml.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
OUT = sys.argv[1]

TITLE = 'Ragnarok: The Whole Story of the Norse End of the World'
MUSIC = ['lightless-dawn', 'long-note-four', 'ossuary-6-air', 'echoes-of-time-v2', 'dark-times', 'winter-reflections',
         'healing']        # the pieces finish.py's BEDS use, in order of first use


def music_title(slug):
    src = open(os.path.join(ROOT, 'music', f'km-{slug}.source.txt')).read()
    return re.search(r'^Title: (.+)$', src, re.M).group(1).strip()


def music_lines():
    out = []
    for s in MUSIC:
        out += [f'"{music_title(s)}" Kevin MacLeod (incompetech.com)',
                'Licensed under Creative Commons: By Attribution 4.0 License',
                'http://creativecommons.org/licenses/by/4.0/', '']
    return out


def voice_credit():
    """films/ragnarok/voice-credit.txt wins (set it if the narration moves to another service); otherwise the
    Gemini voice named in the narration workflow."""
    own = os.path.join(HERE, 'voice-credit.txt')
    if os.path.exists(own):
        return open(own).read().strip()
    wf = open(os.path.join(ROOT, '.github', 'workflows', 'narration-ragnarok.yml')).read()
    voice = re.search(r'TTS_VOICE:\s*"?([A-Za-z]+)', wf)
    return (f'Narration: a synthetic voice (Google Gemini text-to-speech, voice "{voice.group(1) if voice else "?"}"), '
            'reading a script written and fact-checked for this film.')


chapters = open(os.path.join(OUT, 'chapters.txt')).read().strip()
assert chapters.startswith('0:00'), 'the first chapter must start at 0:00'

description = f"""The Norse gods are told exactly how they will die. This is Ragnarok told whole and in order: Balder's dreams and death, Loki bound, three winters with no summer, the wolf that swallows the sun, the ship made of dead men's nails, the last battle, the fire, and the green earth that rises afterwards.

Along the way: who is actually telling this story, which famous details come from only one source, and how much of the ending is Christian. Drawn in ink and watercolour.

CHAPTERS
{chapters}

SOURCES
Voluspa (The Seeress's Prophecy), Baldrs draumar (Balder's Dreams) and Vafthrudnismal (The Lay of Vafthrudnir), from the Poetic Edda. Quoted in the translation of Henry Adams Bellows (1923), with his stanza numbers.
https://sacred-texts.com/neu/poe/poe03.htm
https://sacred-texts.com/neu/poe/poe13.htm
https://sacred-texts.com/neu/poe/poe05.htm
Snorri Sturluson, Edda (c. 1220), Gylfaginning chapters 49-53: retold in our own words, not quoted.
Saxo Grammaticus, Gesta Danorum, Book 3 (c. 1200), for the other version of Balder's death.
Manuscripts: Codex Regius, GKS 2365 4to (c. 1270); Hauksbok, AM 544 4to (14th century).
Stones: the Gosforth Cross, Cumbria (c. 920-950); the cross-slab at Kirk Andreas, Isle of Man ("Thorwald's Cross").
Terry Gunnell and Annette Lassen (eds.), The Nordic Apocalypse: Approaches to Voluspa and Nordic Days of Judgement (Brepols, 2013).
John McKinnell, "Voluspa and the Feast of Easter", Alvissmal 12 (2008).
Bo Graslund and Neil Price, "Twilight of the gods? The 'dust veil event' of AD 536 in critical perspective", Antiquity 86 (2012), 428-443.
John Lindow, Norse Mythology: A Guide to the Gods, Heroes, Rituals, and Beliefs (Oxford, 2001).

A note on certainty: nobody knows when the Seeress's Prophecy was composed; "around the year 1000" is a common estimate, not a fact. The figures on the Gosforth and Kirk Andreas stones carry no names; the readings given here are the usual ones. The stanza about the "mighty lord" survives only in Hauksbok. The link between the great winter and the cold years after 536 is a hypothesis. In the narration Bellows's Baldr, Othin and Hoth are spoken as Balder, Odin and Hod. If you can correct anything here, please tell us in the comments.

Written and drawn for Myths in Ink. Every picture in this film is drawn by code, stroke by stroke; no AI-generated images.
{voice_credit()}

MUSIC
""" + '\n'.join(music_lines()).rstrip() + '\n'

assert len(description) <= 5000, f'description is {len(description)} characters; YouTube allows 5,000'
open(os.path.join(OUT, 'description.txt'), 'w').write(description)

SHORTS = [
    ('Odin knew exactly how he would die',
     'He woke a dead woman to ask, and she told him. He rode out anyway. '
     f'From our film "{TITLE}". Sources: Baldrs draumar; Voluspa 28-29, 53; Vafthrudnismal 52-53 (tr. H. A. Bellows, 1923). '
     '#Ragnarok #NorseMythology #MythsInInk'),
    ('The wolf that swallows the sun',
     'At Ragnarok a wolf finally catches the sun. The old poems disagree about which wolf, and one adds that she had a '
     f'daughter first. From our film "{TITLE}". Sources: Voluspa 40; Vafthrudnismal 46-47; Snorri, Gylfaginning 51. '
     '#Ragnarok #Fenrir #MythsInInk'),
    ('Two people survive Ragnarok',
     'Their names are Lif and Lifthrasir. They hide in a wood and live on morning dew. '
     f'From our film "{TITLE}". Sources: Vafthrudnismal 44-45; Voluspa 57; Snorri, Gylfaginning 53. '
     '#Ragnarok #NorseMythology #MythsInInk'),
]
tail = '\n\nMusic: ' + '; '.join(f'"{music_title(s)}" Kevin MacLeod (incompetech.com)' for s in MUSIC) + \
    ', licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/'
with open(os.path.join(OUT, 'shorts-descriptions.txt'), 'w') as fh:
    for k, (t, d) in enumerate(SHORTS, 1):
        fh.write(f'== short{k}\nTitle: {t}\n\n{d}{tail}\n\n')

TAGS = ['Ragnarok', 'Norse mythology', 'Ragnarok explained', 'Odin', 'Thor', 'Loki', 'Baldr', 'Fenrir', 'Voluspa',
        'Poetic Edda', 'Prose Edda', 'Snorri Sturluson', 'Norse myths explained', 'mythology documentary', 'Myths in Ink']
open(os.path.join(OUT, 'tags.txt'), 'w').write(', '.join(TAGS) + '\n')

credits = f"""# Credits: {TITLE}

Myths in Ink, film 2.

## Pictures
Every picture is drawn by code for this film (films/ragnarok/src in Jsingh-26/kids-video-jobs): ink strokes, washes and
paper made stroke by stroke. No AI-generated images, no stock footage, nothing reused from Glow Films.

## Fonts
EB Garamond (SIL Open Font License 1.1, films/ragnarok/fonts/OFL-EBGaramond.txt) and Kalam (SIL Open Font License 1.1).

## Narration
{voice_credit()}

## Music (Creative Commons Attribution 4.0; the same lines go in the description)
""" + '\n'.join(music_lines()).rstrip() + """

## Texts quoted (public domain in the US and the UK)
- Henry Adams Bellows, The Poetic Edda (1923; Bellows died 1939): Voluspa, Baldrs draumar, Vafthrudnismal.
- Two short Old Norse phrases (Gylfaginning 49, Voluspa refrain), medieval text; "Let Hel hold what she has" is our rendering.
Paraphrased only, not quoted: Snorri's Gylfaginning (Brodeur's 1916 translation is still in UK copyright), Saxo.

## Scholarship consulted
Gunnell and Lassen (2013); McKinnell (2008); Graslund and Price (2012); Lindow (2001).
"""
open(os.path.join(OUT, 'CREDITS.md'), 'w').write(credits)
print(f'description {len(description)} characters; shorts, tags and CREDITS.md written')
