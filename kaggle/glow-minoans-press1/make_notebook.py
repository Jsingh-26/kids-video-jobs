#!/usr/bin/env python3
"""Builds kaggle/NAME/NAME-part1.ipynb from films/NAME (readable source). "Start Kaggle render" runs it just before it starts the notebook, so the repo keeps one copy of the source.
One private Kaggle notebook on GPU T4 x2: Blender 5.3 Cycles renders, stops itself after HOURS, keeps everything in the notebook's own private output. It holds no keys and sends nothing anywhere."""
import base64,io,json,os,tarfile
HERE=os.path.dirname(os.path.abspath(__file__)); NAME=os.path.basename(HERE); SRC=os.path.join(HERE,'..','..','films',NAME); HOURS=11.0
F=sorted(os.path.relpath(os.path.join(d,f),SRC) for d,_,fs in os.walk(SRC) for f in fs if '__pycache__' not in d and not f.endswith('.md')); buf=io.BytesIO()
with tarfile.open(fileobj=buf,mode='w:xz') as t:
    for f in F: data=open(os.path.join(SRC,f),'rb').read(); ti=tarfile.TarInfo(f.replace(os.sep,'/')); ti.size=len(data); t.addfile(ti,io.BytesIO(data))
blob=base64.b64encode(buf.getvalue()).decode()
src=f'''# {NAME}: 3D sets rendered with Blender Cycles on both T4 cards. Built by kaggle/{NAME}/make_notebook.py. Accelerator GPU T4 x2, Internet on.
# Stops itself after {HOURS:g} h and keeps what is done. Holds no keys; installs public packages only. All pictures stay in this private notebook's output.
import base64, io, os, subprocess, sys, tarfile, time
T0 = time.time()
S = '/kaggle/temp/{NAME}'
os.makedirs(S, exist_ok=True)
tarfile.open(fileobj=io.BytesIO(base64.b64decode({blob!r})), mode='r:xz').extractall(S)
p = subprocess.run([sys.executable, S + '/run.py', '{HOURS:g}'], env=dict(os.environ, PACK_T0=str(T0), PYTHONUNBUFFERED='1'))
print(open('/kaggle/working/SUMMARY.txt').read() if os.path.exists('/kaggle/working/SUMMARY.txt') else 'no summary')
if p.returncode:
    raise SystemExit('stopped with an error, see log.txt in the output')
'''
nb={'cells':[{'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':src.splitlines(keepends=True)}],'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}},'nbformat':4,'nbformat_minor':4}
json.dump(nb,open(os.path.join(HERE,NAME+'-part1.ipynb'),'w'),indent=0); print('WROTE',NAME+'-part1.ipynb',len(F),'files,',len(blob)//1000,'KB of source')
