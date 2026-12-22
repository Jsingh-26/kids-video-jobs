import json,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/tmp/kk/kokoro-v1.0.onnx','/tmp/kk/voices-v1.0.bin')
# 'Mydus' is a respelling: Kokoro reads Midas as MEE-dus
L=["Everything King Mydus touched turned to gold.","He had asked the god Bacchus for exactly that.","He broke an oak twig, and it shone gold.","Delighted, he called for a feast.","Then he lifted the bread. It hardened in his hand."]
o=[]
for i,t in enumerate(L):
    a,sr=k.create(t,voice='bm_george',speed=0.9,lang='en-gb')
    e=np.abs(a)>0.012; s,f=np.argmax(e),len(a)-np.argmax(e[::-1]); a=a[max(0,s-200):f+1200]
    sf.write(f'voice/l{i+1}.wav',a,sr); 
    # word-ish pauses: envelope gaps
    env=np.array([np.abs(a[j:j+240]).max() for j in range(0,len(a),240)]); o.append(dict(i=i+1,text=t,dur=round(len(a)/sr,3)))
    print(i+1,round(len(a)/sr,2),t); print('  gaps',[round(j*240/sr,2) for j in range(1,len(env)) if env[j]<0.02 and env[j-1]>=0.02])
json.dump(o,open('voice/dur.json','w'))
