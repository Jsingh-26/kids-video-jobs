import json,io,os,time,hashlib,zipfile,requests,contextlib,datetime as dt
IG='instagram_rafty-oldie'; GH='github_bat-jolt'
R=requests.get(DATA,timeout=60).json()[NAME]; STATE=f'/home/user/reel-{NAME}.json'
now=lambda: dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)+dt.timedelta(hours=5,minutes=30)
slot=dt.datetime.strptime(R['slot'],'%Y-%m-%d %H:%M')
def tool(slug,args,acc):
    with contextlib.redirect_stdout(io.StringIO()): r,e=run_composio_tool(slug,args,account=acc)
    if e: raise SystemExit(f'STOP {slug}: '+str(e)[:400])
    return r['data']
def posted():
    m=tool('INSTAGRAM_GET_IG_USER_MEDIA',{'ig_user_id':'me','limit':50,'fields':'id,caption,permalink,timestamp,is_ai_generated'},IG)['data']
    return [x for x in m if (x.get('caption') or '').split('\n')[0].strip()==R['caption'].split('\n')[0].strip()]
class Web(io.RawIOBase):                      # reads one file out of a big zip without fetching all of it
    def __init__(s,u): s.u=u;s.p=0;s.n=int(requests.get(u,headers={'Range':'bytes=0-0'},timeout=60).headers['Content-Range'].split('/')[1])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def readinto(s,b):
        if s.p>=s.n or not len(b): return 0
        d=requests.get(s.u,headers={'Range':f'bytes={s.p}-{min(s.n,s.p+len(b))-1}'},timeout=100).content; b[:len(d)]=d; s.p+=len(d); return len(d)
def video():
    v=R['video']
    if 'artifact' in v:
        a=tool('GITHUB_DOWNLOAD_AN_ARTIFACT',{'owner':'Jsingh-26','repo':'kids-video-jobs','artifact_id':v['artifact']},GH)
        z=zipfile.ZipFile(io.BufferedReader(Web(a['artifact_file']['s3url']),buffer_size=8<<20)); b=z.read([n for n in z.namelist() if n.split('/')[-1]==v['member']][0])
    else:
        c=tool('GITHUB_GET_REPOSITORY_CONTENT',{'owner':'Jsingh-26','repo':v['repo'],'path':v['path'],'ref':v['ref']},GH)['content']; b=requests.get(c['download_url'],timeout=150).content
    if hashlib.sha256(b).hexdigest()!=R['sha256']: raise SystemExit('STOP: not the approved file')
    p=f'/home/user/{NAME}-reel.mp4'; open(p,'wb').write(b); return p,len(b)
def prepare(dry=False):
    if posted(): raise SystemExit('STOP: already on Instagram: '+posted()[0]['permalink'])
    if not dry and not R['caption_ok']: raise SystemExit('STOP: the caption still needs Jaspreet\'s yes')
    if not dry and not (slot-dt.timedelta(hours=2)<now()<slot+dt.timedelta(hours=3)): raise SystemExit(f'STOP: slot is {slot}, now {now()}')
    p,n=video(); c=requests.get(R['cover_url'],timeout=60)
    if c.status_code!=200 or c.content[:2]!=b'\xff\xd8': raise SystemExit('STOP: cover not reachable')
    u,e=upload_local_file(p)
    if e: raise SystemExit('STOP upload: '+str(e)[:300])
    u=u.get('data',u); print('file ok',n,'cover ok',len(c.content),'uploaded, key',bool(u.get('s3key')))
    if dry: return print('DRY: no container made')
    d=tool('INSTAGRAM_POST_IG_USER_MEDIA',{'ig_user_id':'me','media_type':'REELS','video_file':{'name':f'{NAME}.mp4','mimetype':'video/mp4','s3key':u['s3key']},'cover_url':R['cover_url'],'caption':R['caption'],'share_to_feed':True,'is_ai_generated':True},IG)
    json.dump({'id':d['id']},open(STATE,'w')); print('CONTAINER',d['id'])
def publish(cid=None):
    if now()<slot: raise SystemExit(f'STOP: too early, slot {slot}, now {now()}')
    if posted(): raise SystemExit('STOP: already on Instagram: '+posted()[0]['permalink'])
    if not cid:
        if not os.path.exists(STATE): raise SystemExit('STOP: no container kept here. Give its number: publish("..."), or run prepare() again')
        cid=json.load(open(STATE))['id']
    s=tool('INSTAGRAM_GET_POST_STATUS',{'creation_id':cid},IG)
    if s.get('status_code')!='FINISHED': raise SystemExit('NOT READY, try publish() again in a minute: '+str(s)[:200])
    if os.path.exists(STATE): os.rename(STATE,STATE+'.used')            # one publish call per container, whatever its answer
    with contextlib.redirect_stdout(io.StringIO()): r,e=run_composio_tool('INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH',{'ig_user_id':'me','creation_id':cid,'max_wait_seconds':60},account=IG)
    print('publish answer',str(e or r)[:200]); time.sleep(15); check()
def check():
    x=posted(); print('ON INSTAGRAM' if len(x)==1 else f'{len(x)} FOUND',[(i['permalink'],i['timestamp'],i['is_ai_generated'],i['caption'].strip()==R['caption'].strip()) for i in x])
def public():
    c=requests.get('https://www.youtube.com/oembed',params={'url':'https://www.youtube.com/watch?v='+R['youtube'],'format':'json'},timeout=30).status_code
    print('Short is public' if c==200 else f'Short is NOT public yet ({c})'); return c==200
def cover(really=False):
    if not R['cover_entry']: return print('this Short already has its cover')
    if really and not public(): raise SystemExit('STOP: a cover sent before the Short is public is lost')
    W={'owner':'Jsingh-26','repo':'kids-video-jobs'}; BR='claude/project-thread-8ak3tv'
    runs=lambda: tool('GITHUB_LIST_WORKFLOW_RUNS_FOR_A_REPOSITORY',{**W,'branch':BR,'per_page':10},GH)['workflow_runs']
    old={x['id'] for x in runs()}; n=[]
    tool('GITHUB_CREATE_A_WORKFLOW_DISPATCH_EVENT',{**W,'workflow_id':'youtube-dates.yml','ref':BR,'inputs':json.dumps({'cover':R['cover_entry'],'really_change':'true' if really else 'false'})},GH)
    for _ in range(30):
        time.sleep(5); n=[x for x in runs() if x['id'] not in old]
        if n and n[0]['status']=='completed': break
    print([(x['display_title'],x['status'],x['conclusion'],x['html_url']) for x in n])
