import json,time,urllib.request,urllib.error,hashlib,os
SPACING=float(os.environ.get('GK_SPACING','2.2'))
_last=[0]
def get(u,cache=True):
    f='cache/'+hashlib.md5(u.encode()).hexdigest()+'.json'
    if cache and os.path.exists(f): return json.load(open(f))
    for i in range(8):
        w=SPACING-(time.time()-_last[0])
        if w>0: time.sleep(w)
        _last[0]=time.time()
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'accept':'application/json'}),timeout=30))
            json.dump(d,open(f,'w'));return d
        except urllib.error.HTTPError as e:
            if e.code==404: return None
            time.sleep(10+i*10)
        except Exception: time.sleep(5)
    return None
