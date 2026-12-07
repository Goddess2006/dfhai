from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urljoin
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor
import json,re,hashlib
ROOT=Path(__file__).resolve().parents[1]
URLS={'home':'https://www.nmcromania.ro/','wo2':'https://www.nmcromania.ro/brau-decorativwo2-wallstyl','wl1':'https://www.nmcromania.ro/brau-decorativwl1-wallstyl','il18':'https://www.nmcromania.ro/cornisa-led-il18-121x90x2000'}
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.images=[];self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='img':self.images.append({k:v for k,v in a.items() if k in ['src','data-src','alt','class','width','height']})
  if tag=='a' and a.get('href'):self.links.append(a['href'])
def get(url):
 with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=45) as r:return r.read(),r.status

def fetch(pair):
 key,url=pair
 raw,status=get(url);s=raw.decode('utf-8');p=Parser();p.feed(s)
 (ROOT/'sources'/f'{key}.html').write_bytes(raw)
 ld=[]
 for b in re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',s,re.S):
  try:ld.append(json.loads(b))
  except:pass
 result={'url':url,'checkedAt':'2026-12-07','httpStatus':status,'images':p.images,'schema':ld}
 (ROOT/'sources'/f'{key}.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
 imgs=[i for i in p.images if any(t in (i.get('alt','')+' '+i.get('src','')).lower() for t in [key,'logo'])]
 print(key,json.dumps(imgs[:10],ensure_ascii=False))
 print('SCHEMA',key,json.dumps(ld,ensure_ascii=False)[:1600])
with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(fetch,URLS.items()))
