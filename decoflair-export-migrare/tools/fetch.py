import urllib.parse,sys,os,gzip,hashlib,urllib.request,concurrent.futures as cf,time
lst,out=sys.argv[1],sys.argv[2]
urls=[u.strip() for u in open(lst) if u.strip()]
def key(u): return hashlib.md5(u.encode()).hexdigest()
def get(u):
    p=os.path.join(out,key(u)+'.html.gz')
    if os.path.exists(p): return 0
    for i in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u,safe=':/?=&%'),headers={'User-Agent':'Mozilla/5.0 catalog-export'}),timeout=60)
            d=r.read(); gzip.open(p,'wb').write(d); return 1
        except Exception as e:
            time.sleep(2*(i+1)); err=e
    print('FAIL',u,err,flush=True); return -1
with cf.ThreadPoolExecutor(6) as ex:
    r=list(ex.map(get,urls))
print('done',r.count(1),'fail',r.count(-1))
