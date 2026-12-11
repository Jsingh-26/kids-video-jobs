"""YouTube package for Myths in Ink film 1, written from the finished build.

    python3 films/persephone/package.py OUT_DIR

Reads OUT_DIR/chapters.txt (finish.py) and the music the mix used, and writes OUT_DIR/description.txt (the film),
OUT_DIR/shorts-descriptions.txt, OUT_DIR/tags.txt and OUT_DIR/CREDITS.md. The narration credit comes from
audio/persephone/model.txt and the voice named in .github/workflows/narration-persephone.yml.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
OUT = sys.argv[1]

TITLE = 'Persephone and Hades: The Oldest Version of the Myth'
MUSIC = ['night-vigil', 'teller-of-the-tales', 'angevin', 'ascending-the-vale', 'heart-of-nowhere', 'lost-time',
         'decline', 'suonatore-di-liuto', 'healing']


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
    """films/persephone/voice-credit.txt wins (set it if the narration moves to another service); otherwise the
    Gemini voice named in the narration workflow."""
    own = os.path.join(HERE, 'voice-credit.txt')
    if os.path.exists(own):
        return open(own).read().strip()
    wf = open(os.path.join(ROOT, '.github', 'workflows', 'narration-persephone.yml')).read()
    voice = re.search(r'TTS_VOICE:\s*"?([A-Za-z]+)', wf)
    return (f'Narration: a synthetic voice (Google Gemini text-to-speech, voice "{voice.group(1) if voice else "?"}"), '
            'reading a script written and fact-checked for this film.')


chapters = open(os.path.join(OUT, 'chapters.txt')).read().strip()
assert chapters.startswith('0:00'), 'the first chapter must start at 0:00'

description = f"""Everyone says Persephone ate six pomegranate seeds. The oldest poem that tells her story says one, and it isn't a love story.
This is the myth as the Homeric Hymn to Demeter tells it: a daughter given away in secret, a mother's search, and a famine that forced Zeus to bargain.

Then: what the Roman poet Ovid changed, where the six seeds really come from, and what is known (and not known) about the Mysteries of Eleusis. Drawn in ink and watercolour.

CHAPTERS
{chapters}

SOURCES
Homeric Hymn 2, to Demeter (c. 650-550 BCE). Quoted in the translation of Hugh G. Evelyn-White (1914): lines 2-3, 8, 77-78, 83-87, 371-374, 411-413, 480-482; also cited: 208-210 (the kykeon), 445-447 (a third of the year).
https://www.theoi.com/Text/HomericHymns1.html
Ovid, Metamorphoses 5.341-661. Quoted in the translation of Brookes More (1922): line 5.395. Seven seeds: 5.534-538. The year divided equally: 5.564-571.
https://www.theoi.com/Text/OvidMetamorphoses5.html
Ovid, Fasti 4.393-620 (paraphrased). Three seeds: 4.607-608. Six months: 4.613-614.
https://www.theoi.com/Text/OvidFasti4.html
Hesiod, Theogony 912-914. Apollodorus, Library 1.5.1-3. Homer, Odyssey 10.491.
Claudian, De Raptu Proserpinae 2.273-306 (c. 395-397 CE).
Cicero, On the Laws 2.36. Hippolytus, Refutation of All Heresies 5.8.39.
Nathaniel Hawthorne, "The Pomegranate Seeds", in Tanglewood Tales (1853).
https://www.gutenberg.org/ebooks/976
Helene P. Foley (ed.), The Homeric Hymn to Demeter: Translation, Commentary, and Interpretive Essays (Princeton, 1994).
N. J. Richardson (ed.), The Homeric Hymn to Demeter (Oxford, 1974).
Walter Burkert, Ancient Mystery Cults (Harvard, 1987).

A note on certainty: the Hymn does not say which season Persephone spends below, and scholars disagree. Nobody knows what was shown in the hall at Eleusis. The earliest "six seeds" we could find is Hawthorne (1853); if you know an earlier one, please tell us in the comments.

Written and drawn for Myths in Ink. Every picture in this film is drawn by code, stroke by stroke; no AI-generated images.
{voice_credit()}

MUSIC
""" + '\n'.join(music_lines()).rstrip() + '\n'

assert len(description) <= 5000, f'description is {len(description)} characters; YouTube allows 5,000'
open(os.path.join(OUT, 'description.txt'), 'w').write(description)

SHORTS = [
    ("Persephone didn't eat six pomegranate seeds",
     'The oldest Greek poem says one seed. Ovid says seven, then three. The six? The earliest we can find is 1853. '
     f'From our film "{TITLE}". Sources: Homeric Hymn to Demeter 371-372; Ovid, Metamorphoses 5.534-538; '
     'Fasti 4.607-608; Hawthorne, Tanglewood Tales (1853). #Persephone #GreekMythology #MythsInInk'),
    ("The oldest Persephone myth isn't about Persephone",
     'In the Homeric Hymn to Demeter she is taken in the first forty lines, and then the poem stays with her mother. '
     f'From our film "{TITLE}". Source: Homeric Hymn to Demeter (c. 650-550 BCE), tr. H. G. Evelyn-White. '
     '#Demeter #Persephone #MythsInInk'),
    ('The best-kept secret of the ancient world',
     'For about a thousand years people walked from Athens to Eleusis to see something. Nobody ever wrote down what. '
     f'From our film "{TITLE}". #Eleusis #AncientGreece #MythsInInk'),
]
tail = '\n\nMusic: ' + '; '.join(f'"{music_title(s)}" Kevin MacLeod (incompetech.com)' for s in MUSIC) + \
    ', licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/'
with open(os.path.join(OUT, 'shorts-descriptions.txt'), 'w') as fh:
    for k, (t, d) in enumerate(SHORTS, 1):
        fh.write(f'== short{k}\nTitle: {t}\n\n{d}{tail}\n\n')

TAGS = ['Persephone', 'Hades', 'Demeter', 'Persephone and Hades', 'Greek mythology', 'Homeric Hymn to Demeter',
        'Eleusinian Mysteries', 'pomegranate seeds', 'Ovid Metamorphoses', 'Greek myths explained',
        'mythology documentary', 'ancient Greece', 'Eleusis', 'Proserpina', 'Myths in Ink']
open(os.path.join(OUT, 'tags.txt'), 'w').write(', '.join(TAGS) + '\n')

credits = f"""# Credits: {TITLE}

Myths in Ink, film 1.

## Pictures
Every picture is drawn by code for this film (films/persephone/src in Jsingh-26/kids-video-jobs): ink strokes, washes and
paper made stroke by stroke. No AI-generated images, no stock footage, nothing reused from Glow Films.

## Fonts
EB Garamond (SIL Open Font License 1.1, films/persephone/fonts/OFL-EBGaramond.txt) and Kalam (SIL Open Font License 1.1).

## Narration
{voice_credit()}

## Music (Creative Commons Attribution 4.0; the same lines go in the description)
""" + '\n'.join(music_lines()).rstrip() + """

## Texts quoted (all public domain)
- Homeric Hymn to Demeter, tr. Hugh G. Evelyn-White (1914).
- Ovid, Metamorphoses book 5, tr. Brookes More (1922).
- Nathaniel Hawthorne, "The Pomegranate Seeds", Tanglewood Tales (1853): five words.
Paraphrased only, not quoted: Ovid's Fasti (Frazer's translation is not yet public domain in the US), Claudian, Cicero,
Hippolytus, Apollodorus, Hesiod, Homer.

## Scholarship consulted
Helene P. Foley (1994); N. J. Richardson (1974); Walter Burkert (1985, 1987); George Mylonas (1961).
"""
open(os.path.join(OUT, 'CREDITS.md'), 'w').write(credits)
print(f'description {len(description)} characters; shorts, tags and CREDITS.md written')
