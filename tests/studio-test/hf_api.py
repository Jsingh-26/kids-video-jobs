#!/usr/bin/env python3
"""Compact API listing of public Spaces (test only): endpoint, params with defaults."""
import json, sys
from gradio_client import Client
out = open(sys.argv[1], 'w')
for sp in json.load(open(sys.argv[2])):
    out.write(f'===== {sp}\n'); out.flush()
    try:
        info = Client(sp, verbose=False).view_api(return_format='dict', print_info=False)
        for ep, d in info.get('named_endpoints', {}).items():
            ps = [f"{p.get('parameter_name')}={json.dumps(p.get('parameter_default'))[:60] if p.get('parameter_has_default') else 'REQ'}" for p in d.get('parameters', [])]
            out.write(f'  {ep}: ' + ', '.join(ps) + '\n')
    except Exception as e:
        out.write(f'  FAILED {repr(e)[:300]}\n')
    out.flush()
