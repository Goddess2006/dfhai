import json,sys
from pathlib import Path
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1]
images=[]
for sku in ['wo2','wl1','il18']:
 d=json.loads((ROOT/'sources'/f'{sku}.json').read_text())
 seen=set();n=0
 for i in d['images']:
  url=i.get('src','')
  if '800x800' not in url or url in seen:continue
  seen.add(url);n+=1
  images.append({'file':f'{sku}-{n}.jpg','url':url,'sourcePage':d['url']})
  if n==3:break
images.append({'file':'logo.png','url':'https://www.nmcromania.ro/image/cache/catalog/logo4-307x189.png','sourcePage':'https://www.nmcromania.ro/'})
def fetch(i):
 with urlopen(Request(i['url'],headers={'User-Agent':'Mozilla/5.0'}),timeout=45) as r:raw=r.read();i['httpStatus']=r.status
 (ROOT/'assets'/i['file']).write_bytes(raw);i['bytes']=len(raw)
with ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(fetch,images))
(ROOT/'sources'/'assets.json').write_text(json.dumps(images,ensure_ascii=False,indent=2))
print('Downloaded',len(images),'public product/ambient images')
