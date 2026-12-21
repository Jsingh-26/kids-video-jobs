"""YouTube package for Lost Worlds film 2, "The Bronze Age Collapse: Who Were the Sea Peoples?" (Glow Films), written from the
finished build. Title, description, tags and the rest come from script.md section 8; the YouTube chapters come from the
build (finish.py writes OUT_DIR/chapters.txt with the real times).

    python3 films/bronze/package.py OUT_DIR

Writes OUT_DIR/description.txt (the film), OUT_DIR/shorts-descriptions.txt (the one Short, also posted as an Instagram
Reel), OUT_DIR/tags.txt, OUT_DIR/CREDITS.md and OUT_DIR/package.json (title, channel, playlist, made_for_kids, category,
language, slots: devtools/make_queue.py reads it). The narration credit comes from audio/bronze/model.txt (Kokoro).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
OUT = sys.argv[1]

TITLE = 'The Bronze Age Collapse: Who Were the Sea Peoples?'
CHANNEL_ID = 'UCgCAOt1sETMx0ygwXScsYKw'            # Glow Films (the stories channel, all ages; not Glow Toons)
PLAYLIST = 'Lost Worlds: Ancient Civilizations'     # the owner's name for the series playlist (Dec 17)
PUBLISH_AT = '2027-01-02T21:30:00+05:30'            # Sat 2 Jan 2027, 9:30 PM IST (Lost Worlds goes out on Saturdays)
SHORT_AT = '2027-01-05T21:30:00+05:30'              # Short (also an Instagram Reel) Tue 5 Jan 2027, 9:30 PM IST
MUSIC = ['heart-of-nowhere', 'teller-of-the-tales', 'suonatore-di-liuto', 'ossuary-6-air', 'echoes-of-time-v2',
         'lost-time', 'dark-times', 'long-note-four', 'lightless-dawn', 'decline', 'night-vigil', 'angevin']
# ^ the pieces finish.py's BEDS use, in order of first use (keep the two lists in step)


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
    """films/bronze/voice-credit.txt wins (set it if the narration moves to another voice); otherwise the Kokoro
    model and voice recorded in audio/bronze/model.txt by the narration workflow."""
    own = os.path.join(HERE, 'voice-credit.txt')
    if os.path.exists(own):
        return open(own).read().strip()
    mt = os.path.join(ROOT, 'audio', 'bronze', 'model.txt')
    m = open(mt).read().split() if os.path.exists(mt) else []
    voice = next((w for w in m if w.startswith(('bm_', 'bf_', 'am_', 'af_'))), 'bm_george')
    return (f'Narration: a synthetic voice (Kokoro-82M text-to-speech by hexgrad, Apache 2.0 licence, voice "{voice}"), '
            'reading a script written and fact-checked for this film.')


chapters = open(os.path.join(OUT, 'chapters.txt')).read().strip()
assert chapters.startswith('0:00'), 'the first chapter must start at 0:00'

description = f"""Within one lifetime, around 1200 BCE, the great palace kingdoms of the eastern Mediterranean burned or were abandoned. The only ancient text that names a culprit, a temple wall of Ramesses III in Egypt, blames strangers from the sea. This film opens a case file: one victim, six crime scenes and four suspects (the Sea Peoples, earthquakes, drought, and the palace system itself), and tests each against the ruins, the tablets and the laboratory. It says plainly what can be shown, what is a guess, and what nobody knows.

Chapters
{chapters}

Sources: the Medinet Habu inscription of Ramesses III, Papyrus Harris I, and the Karnak inscription of Merneptah (five short lines quoted from J. H. Breasted, Ancient Records of Egypt, 1906, public domain); letters from Ugarit and Linear B tablets from Pylos (retold in our own words). E. H. Cline, 1177 B.C. (2014, 2021); A. Nur and E. H. Cline, Journal of Archaeological Science (2000); K.-G. Hinzen et al., Bulletin of the Seismological Society of America (2018); D. Kaniewski et al., PLOS ONE (2013); D. Langgut, I. Finkelstein and T. Litt, Tel Aviv (2013); S. Manning et al., Nature (2023); M. Feldman et al., Science Advances (2019); W. Powell et al., Science Advances (2022) on the Uluburun tin; J. Millek (2023); T. Bryce on Hattusa and Carchemish.

Dates are approximate and differ between chronologies. No real person in this film is drawn with a face.

Written and sourced by Glow Films. Illustrations drawn in our own code, stroke by stroke; no AI-generated images.
{voice_credit()}

Next in Lost Worlds: Troy: was there a real Trojan War?

Music
""" + '\n'.join(music_lines()).rstrip() + '\n\n#BronzeAge #SeaPeoples #History\n'

assert len(description) <= 5000, f'description is {len(description)} characters; YouTube allows 5,000'
assert '<' not in description and '>' not in description, 'YouTube refuses < and > in a description'
open(os.path.join(OUT, 'description.txt'), 'w').write(description)

# the one Short (script 7, Short 1); posted on YouTube and as an Instagram Reel, so no YouTube-only wording
SHORTS = [
    ('The "invaders" brought their children',
     'An Egyptian temple wall of about 1177 BCE shows the "Sea Peoples" as invaders. But in the corner of the land '
     'battle, the carts carry women and children, and at Ashkelon, where newcomers settled, four infants were buried '
     f'under the floors of their houses. From our film "{TITLE}" (Lost Worlds, Glow Films). Sources: the Medinet Habu '
     'reliefs; M. Feldman et al., Science Advances (2019). #BronzeAge #SeaPeoples #History'),
]
tail = '\n\nMusic: ' + '; '.join(f'"{music_title(s)}" Kevin MacLeod (incompetech.com)' for s in MUSIC[:1]) + \
    ', licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/'
with open(os.path.join(OUT, 'shorts-descriptions.txt'), 'w') as fh:
    for k, (t, d) in enumerate(SHORTS, 1):
        fh.write(f'== short{k}\nTitle: {t}\n\n{d}{tail}\n\n')

TAGS = ['Bronze Age collapse', 'Sea Peoples', 'who were the Sea Peoples', '1177 BC', 'Late Bronze Age', 'Ramesses III',
        'Medinet Habu', 'Hittites', 'Hattusa', 'Mycenae', 'Mycenaean Greece', 'Ugarit', 'Philistines',
        'Uluburun shipwreck', 'ancient history documentary', 'history documentary', 'lost civilizations', 'Lost Worlds',
        'archaeology']
assert sum(len(t) + 1 for t in TAGS) < 500, 'YouTube allows 500 characters of tags'
open(os.path.join(OUT, 'tags.txt'), 'w').write(', '.join(TAGS) + '\n')

json.dump(dict(title=TITLE, channel_id=CHANNEL_ID, channel='Glow Films', playlist_name=PLAYLIST, made_for_kids=False,
               category_id='27', language='en-GB', publish_at=PUBLISH_AT, short_publish_at=SHORT_AT,
               shorts=[dict(title=t, made_for_kids=False, also='Instagram Reel') for t, _ in SHORTS]),
          open(os.path.join(OUT, 'package.json'), 'w'), indent=1)

credits = f"""# Credits: {TITLE}

Lost Worlds, film 2 (Glow Films).

## Pictures
Every picture is drawn by code for this film (films/bronze/src in Jsingh-26/kids-video-jobs): ink strokes, washes and
paper made stroke by stroke. No AI-generated images, no stock footage. Coastlines from Natural Earth (public domain).

## Fonts
EB Garamond (SIL Open Font License 1.1, films/bronze/fonts/OFL-EBGaramond.txt) and Kalam (SIL Open Font License 1.1).

## Narration
{voice_credit()}

## Music (Creative Commons Attribution 4.0; the same lines go in the description)
""" + '\n'.join(music_lines()).rstrip() + """

## Texts quoted (public domain in the US and the UK)
- J. H. Breasted, Ancient Records of Egypt (1906; Breasted died 1935): five short lines, 49 words, from vol. IV
  (Medinet Habu, Papyrus Harris I) and vol. III (Karnak), each read word for word on two scans (script.md, quotes record).
Paraphrased only, not quoted: the Ugarit letters, the Pylos tablets, and the modern studies named in the description.
"""
open(os.path.join(OUT, 'CREDITS.md'), 'w').write(credits)
print(f'description {len(description)} characters; short, tags, package.json and CREDITS.md written')
