#!/usr/bin/env python3
"""Keep the Upload workflow's video box empty, so a press uploads every film in queue/youtube-upload.txt.

Run it (and commit the workflow) if the box default ever gets filled in again. GitHub's own run
token can't edit workflow files, so this is run from a person's or Claude's push.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WF = os.path.join(ROOT, '.github', 'workflows', 'youtube-upload.yml')

s = open(WF).read()
pat = re.compile(r'(\n      video:\n(?:        .*\n)*?        default: )"[^"]*"')
if not pat.search(s):
    sys.exit('Could not find the video input default in ' + WF)
new = pat.sub(lambda m: m.group(1) + '""', s, count=1)
if new != s:
    open(WF, 'w').write(new)
print('Upload box default: (empty: a press uploads every queued film)')
