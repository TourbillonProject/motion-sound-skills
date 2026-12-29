import json,os,subprocess,sys,time,urllib.request,concurrent.futures as cf
os.makedirs('raw',exist_ok=True);P=json.load(open('picked.json'));t0=time.time()
def g(o):
    f=f"raw/{o['id']}.wav"
    if os.path.exists(f) and os.path.getsize(f)==o['size']:return 0
    for k in range(4):
        try:
            d=urllib.request.urlopen(urllib.request.Request(f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{o['split']}/{o['id']}.wav",headers={'User-Agent':'python'}),timeout=60).read()
            if d[:4]==b'RIFF':open(f,'wb').write(d);return 0
        except Exception as e:err=e;time.sleep(3*(k+1))
    return 1
with cf.ThreadPoolExecutor(12) as e:print('failed',sum(e.map(g,P)),'of',len(P),round(time.time()-t0),'s')
