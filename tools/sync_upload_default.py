#!/usr/bin/env python3
"""Set the Upload workflow's video box default to the first film in queue/youtube-upload.txt.

Run it (and commit the workflow) whenever the queue changes, so Run workflow opens with the next
film filled in and the run is named after it. GitHub's own run token can't edit workflow files, so
this is run from a person's or Claude's push, not from the upload run.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, 'queue', 'youtube-upload.txt')
WF = os.path.join(ROOT, '.github', 'workflows', 'youtube-upload.yml')

head = ''
for line in open(QUEUE):
    line = line.strip()
    if line and not line.startswith('#'):
        head = line.split()[0]
        break
s = open(WF).read()
pat = re.compile(r'(\n      video:\n(?:        .*\n)*?        default: )"[^"]*"')
if not pat.search(s):
    sys.exit('Could not find the video input default in ' + WF)
new = pat.sub(lambda m: m.group(1) + '"' + head + '"', s, count=1)
if new != s:
    open(WF, 'w').write(new)
print('Upload box default:', head or '(empty: queue is empty)')
