"""raw FSD50K clips -> trimmed, levelled, catalogued library. run: clean.py RAWDIR OUTDIR"""
import sys,json,wave,re,subprocess,pathlib,collections,shutil
import numpy as np, imageio_ffmpeg
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
FF=imageio_ffmpeg.get_ffmpeg_exe();SR=44100;RAW=pathlib.Path(sys.argv[1]);OUT=pathlib.Path(sys.argv[2])
BED={'stream','rain','wind','insects','fire','frogs','thunder','birds'}
def read(p):
    w=wave.open(str(p));x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
    return x.reshape(-1,w.getnchannels()).mean(1) if w.getnchannels()>1 else x
def hp(x,f=35):
    X=np.fft.rfft(x,len(x)+4096);q=np.fft.rfftfreq(len(x)+4096,1/SR)+1e-6;return np.fft.irfft(X/np.sqrt(1+(f/q)**6))[:len(x)]
def env(x,h=220):
    k=len(x)//h;return np.sqrt((x[:k*h].reshape(k,h)**2).mean(1)+1e-14)
def one(o):
    try:x=read(RAW/f"{o['id']}.wav")
    except Exception:return []
    if len(x)<SR*.05:return []
    clip=np.mean(np.abs(x)>.985);x=hp(x-x.mean());pk=np.abs(x).max()
    if pk<.004 or clip>.002:return []
    r=[];h=220;bed=o['cat'] in BED and len(x)>SR*2.5
    if bed:
        n=min(len(x),SR*20);e=env(x);on=np.where(e>e.max()*10**(-45/20))[0];x=x[on[0]*h:(on[-1]+1)*h][:n];e=env(x)
        if len(x)<SR*2:return []
        rms=np.sqrt((x**2).mean());g=min(10**(-24/20)/rms,10**(-2/20)/np.abs(x).max())
        if 20*np.log10(rms+1e-9)<-62:return []
        r=[(x*g,.06,.25,'bed',-20*np.log10(np.abs(x).max()/rms))]
    else:
        e=env(x);floor=np.percentile(e,8) if len(e)>60 else 0;top=e.max();thr=max(top*10**(-34/20),floor*2.2);on=e>thr
        gap=int(.13*SR/h);seg=[];i=0
        while i<len(on):
            if on[i]:
                j=i;q=i
                while q<len(on) and q-j<=gap:
                    if on[q]:j=q
                    q+=1
                seg.append((i,j+1));i=j+1
            i+=1
        c=[]
        for a,b in seg:
            p=e[a:b].max();snr=20*np.log10(p/(floor+1e-6)) if floor else 40
            if p<top*.2 or snr<24 or (b-a)*h/SR<.02:continue
            y=x[max(0,a*h-int(.004*SR)):min(len(x),b*h+int(.05*SR))][:int(SR*8)]
            c.append((snr+20*np.log10(p/top),y))
        c.sort(key=lambda z:-z[0])
        for s,y in c[:3]:r.append((y*10**(-3/20)/np.abs(y).max(),.0015,min(.05,len(y)/SR*.25),'hit',s))
    res=[]
    for y,fi,fo,kind,s in r:
        a,b=max(1,int(fi*SR)),max(1,int(fo*SR));y=y.copy();y[:a]*=np.linspace(0,1,a);y[-b:]*=np.linspace(1,0,b)
        e=env(y,110);k=int(e.argmax());atk=int(np.argmax(e>=e.max()*.35));X=np.abs(np.fft.rfft(y))**2;q=np.fft.rfftfreq(len(y),1/SR)
        res.append(dict(o=o,kind=kind,score=float(s),dur=round(len(y)/SR,3),attack=round(atk*110/SR,3),peak=round(k*110/SR,3),centroid=int((X*q).sum()/X.sum()),rms=round(float(20*np.log10(np.sqrt((y**2).mean()))),1),pcm=(np.clip(y,-1,1)*32767).astype('<i2').tobytes()))
    return res
def slug(t):
    w=re.sub(r'\.(wav|aiff?|mp3|ogg|flac|m4a)$','',t.lower());w=re.findall(r'[a-z]{3,}',w);w=[a for a in w if a not in('wav','the','and','aif','with','mono','stereo','mp3','sound','effect','freesound','for','from','edit','take','track','file','raw')];return '-'.join(w[:3])[:28].strip('-') or 'clip'
def enc(a):
    p,pcm=a;subprocess.run([FF,'-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-map_metadata','-1','-c:a','libvorbis','-q:a','5',str(p)],input=pcm,check=True)
if __name__=='__main__':
    P=json.load(open(RAW.parent/'picked.json'));byc=collections.defaultdict(list);n=collections.Counter()
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,P,chunksize=12):
            for k,d in enumerate(r):d['k']=k;byc[d['o']['cat']].append(d)
    if OUT.exists():shutil.rmtree(OUT)
    cat=[];jobs=[]
    for c,L in byc.items():
        q=L[0]['o']['quota'];L.sort(key=lambda d:(d['k'],-d['score']));L=L[:q];(OUT/c).mkdir(parents=True);print(f"{c:18s}{len(L):4d}/{q}")
        for i,d in enumerate(L,1):
            o=d['o'];f=f"{c}/{c}-{i:03d}-{slug(o['title'])}.ogg";jobs.append((OUT/f,d.pop('pcm')))
            cat.append(dict(file=f,category=c,group=o['group'],kind=d['kind'],dur=d['dur'],attack=d['attack'],peak=d['peak'],centroid=d['centroid'],rms=d['rms'],title=o['title'],tags=o['tags'][:12],by=o['uploader'],source=f"https://freesound.org/s/{o['id']}/",license='CC0-1.0'))
    with ThreadPoolExecutor(4) as ex:list(ex.map(enc,jobs))
    (OUT/'catalog.json').write_text('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in cat)+'\n]\n')
    print(len(cat),'sounds',round(sum(p.stat().st_size for p in OUT.rglob('*.ogg'))/1e6,1),'MB',len({x['source'] for x in cat}),'recordings by',len({x['by'] for x in cat}),'people')
