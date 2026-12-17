"""YouTube package for Lost Worlds film 1, "Pompeii: The Last Day, Hour by Hour" (Glow Films), written from the
finished build. Title, description, tags and the rest come from script.md section 8; the YouTube chapters come from the
build (finish.py writes OUT_DIR/chapters.txt with the real times).

    python3 films/pompeii/package.py OUT_DIR

Writes OUT_DIR/description.txt (the film), OUT_DIR/shorts-descriptions.txt (the one Short, also posted as an Instagram
Reel), OUT_DIR/tags.txt, OUT_DIR/CREDITS.md and OUT_DIR/package.json (title, channel, playlist, made_for_kids, category,
language, slots: devtools/make_queue.py reads it). The narration credit comes from audio/pompeii/model.txt (Kokoro).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
OUT = sys.argv[1]

TITLE = 'Pompeii: The Last Day, Hour by Hour'
CHANNEL_ID = 'UCgCAOt1sETMx0ygwXScsYKw'            # Glow Films (the stories channel, all ages; not Glow Toons)
PLAYLIST = 'Lost Worlds: Ancient Civilizations'     # the owner's name for the series playlist (Dec 17)
PUBLISH_AT = '2026-12-26T21:30:00+05:30'            # Sat 26 Dec 2026, 9:30 PM IST (Lost Worlds goes out on Saturdays)
SHORT_AT = '2026-12-29T21:30:00+05:30'              # Short (also an Instagram Reel) Tue 29 Dec 2026, 9:30 PM IST (posting plan he approved Dec 17)
MUSIC = ['heart-of-nowhere', 'teller-of-the-tales', 'suonatore-di-liuto', 'ossuary-6-air', 'echoes-of-time-v2',
         'dark-times', 'lost-time', 'long-note-four', 'lightless-dawn', 'night-vigil', 'decline', 'angevin']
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
    """films/pompeii/voice-credit.txt wins (set it if the narration moves to another voice); otherwise the Kokoro
    model and voice recorded in audio/pompeii/model.txt by the narration workflow."""
    own = os.path.join(HERE, 'voice-credit.txt')
    if os.path.exists(own):
        return open(own).read().strip()
    mt = os.path.join(ROOT, 'audio', 'pompeii', 'model.txt')
    m = open(mt).read().split() if os.path.exists(mt) else []
    voice = next((w for w in m if w.startswith(('bm_', 'bf_', 'am_', 'af_'))), 'bm_george')
    return (f'Narration: a synthetic voice (Kokoro-82M text-to-speech by hexgrad, Apache 2.0 licence, voice "{voice}"), '
            'reading a script written and fact-checked for this film.')


chapters = open(os.path.join(OUT, 'chapters.txt')).read().strip()
assert chapters.startswith('0:00'), 'the first chapter must start at 0:00'

description = f"""On one day in the year 79, Mount Vesuvius buried Pompeii and Herculaneum. It took about eighteen hours, and for most of that time the people of Pompeii were alive and making choices. This film rebuilds those hours from the only eyewitness account that survives, two letters by Pliny the Younger, who was seventeen and watching from across the bay, and from what the layers of pumice and ash record. It also says plainly what is not known, including which month it happened.

Chapters
{chapters}

Sources: Pliny the Younger, Letters 6.16 and 6.20 (three short lines quoted from William Melmoth's translation of 1746, public domain; everything else retold in our own words). Seneca, Natural Questions 6; Strabo, Geography 5.4.8; Suetonius, Titus 8; Cassius Dio 66.21-24. H. Sigurdsson, S. Carey, W. Cornell and T. Pescatore, "The eruption of Vesuvius in A.D. 79", National Geographic Research 1 (1985), for the phases and their times. T. Thompson and others, Antiquity 94 (2020), on Herculaneum. S. Tuck on the survivors. The Getty and the Archaeological Park of Pompeii on the date.

Clock times are modern reconstructions and are approximate. No one in this film is drawn from a portrait.

Written and sourced by Glow Films. Illustrations drawn in our own code, stroke by stroke; no AI-generated images.
{voice_credit()}

Next in Lost Worlds: The Bronze Age Collapse: Who Were the Sea Peoples?

Music
""" + '\n'.join(music_lines()).rstrip() + '\n\n#Pompeii #AncientRome #History\n'

assert len(description) <= 5000, f'description is {len(description)} characters; YouTube allows 5,000'
assert '<' not in description and '>' not in description, 'YouTube refuses < and > in a description'
open(os.path.join(OUT, 'description.txt'), 'w').write(description)

# the one Short (script 7, Short 1); posted on YouTube and as an Instagram Reel, so no YouTube-only wording
SHORTS = [
    ('The only eyewitness to Pompeii was 17',
     'His mother saw a strange cloud climbing out of a mountain across the bay. His uncle, the admiral, offered him a '
     'place on the ship; he said he would rather stay and study. That choice is why we know what happened next. '
     f'From our film "{TITLE}" (Lost Worlds, Glow Films). Source: Pliny the Younger, Letters 6.16, retold in our own '
     'words. #Pompeii #AncientRome #History'),
]
tail = '\n\nMusic: ' + '; '.join(f'"{music_title(s)}" Kevin MacLeod (incompetech.com)' for s in MUSIC[:1]) + \
    ', licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/'
with open(os.path.join(OUT, 'shorts-descriptions.txt'), 'w') as fh:
    for k, (t, d) in enumerate(SHORTS, 1):
        fh.write(f'== short{k}\nTitle: {t}\n\n{d}{tail}\n\n')

TAGS = ['Pompeii', 'Pompeii documentary', 'Mount Vesuvius', 'Vesuvius eruption', 'Pliny the Younger', 'Pliny the Elder',
        'Herculaneum', 'last day of Pompeii', 'Pompeii hour by hour', 'ancient Rome', 'Roman history',
        'history documentary', 'lost cities', 'lost worlds', 'archaeology', 'volcano', '79 AD']
assert sum(len(t) + 1 for t in TAGS) < 500, 'YouTube allows 500 characters of tags'
open(os.path.join(OUT, 'tags.txt'), 'w').write(', '.join(TAGS) + '\n')

json.dump(dict(title=TITLE, channel_id=CHANNEL_ID, channel='Glow Films', playlist_name=PLAYLIST, made_for_kids=False,
               category_id='27', language='en-GB', publish_at=PUBLISH_AT, short_publish_at=SHORT_AT,
               shorts=[dict(title=t, made_for_kids=False, also='Instagram Reel') for t, _ in SHORTS]),
          open(os.path.join(OUT, 'package.json'), 'w'), indent=1)

credits = f"""# Credits: {TITLE}

Lost Worlds, film 1 (Glow Films).

## Pictures
Every picture is drawn by code for this film (films/pompeii/src in Jsingh-26/kids-video-jobs): ink strokes, washes and
paper made stroke by stroke. No AI-generated images, no stock footage. Coastlines from Natural Earth (public domain).

## Fonts
EB Garamond (SIL Open Font License 1.1, films/pompeii/fonts/OFL-EBGaramond.txt) and Kalam (SIL Open Font License 1.1).

## Narration
{voice_credit()}

## Music (Creative Commons Attribution 4.0; the same lines go in the description)
""" + '\n'.join(music_lines()).rstrip() + """

## Texts quoted (public domain in the US and the UK)
- Pliny the Younger, Letters 6.16, in William Melmoth's translation (1746; Melmoth died 1799): three short lines,
  39 words, each found word for word in two independent printed copies (script.md, quotes record).
Paraphrased only, not quoted: Pliny 6.20, Seneca, Strabo, Suetonius, Cassius Dio, and the modern studies named in the
description.
"""
open(os.path.join(OUT, 'CREDITS.md'), 'w').write(credits)
print(f'description {len(description)} characters; short, tags, package.json and CREDITS.md written')
