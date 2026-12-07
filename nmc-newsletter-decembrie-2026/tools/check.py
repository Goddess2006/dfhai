"""Local delivery checks for the Brevo artifact; no email is sent."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,parse_qs
import json,zipfile
R=Path(__file__).resolve().parents[1]
class Check(HTMLParser):
 def __init__(self):super().__init__();self.images=[];self.links=[];self.scripts=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='img':self.images.append(a)
  if tag=='a':self.links.append(a.get('href',''))
  if tag=='script':self.scripts+=1
s=(R/'out/newsletter-brevo.html').read_text();p=Check();p.feed(s)
assert len(s.encode())<90000
assert p.scripts==0
assert '{{ unsubscribe }}' in p.links and '{{ mirror }}' in p.links
assert all(i.get('alt') and i.get('src','').startswith('https://www.nmcromania.ro/') for i in p.images)
assert all(i.get('width') for i in p.images)
for link in p.links:
 if link.startswith('https://'):
  u=urlparse(link);q=parse_qs(u.query)
  assert u.hostname=='www.nmcromania.ro'
  assert q['utm_source']==['brevo'] and q['utm_medium']==['email'] and q['utm_campaign']==['nmc-decembrie-2026']
m=json.loads((R/'products.json').read_text())
assert m['example']['totalProfilesRON']==round(m['products']['wl1']['price']*4,2)
assert all(v['availability'].endswith('InStock') for v in m['products'].values())
gif=R/'assets/chenare-ambient-produs.gif'
assert gif.read_bytes()[:6] in [b'GIF89a',b'GIF87a'] and gif.stat().st_size<5*1024*1024
with zipfile.ZipFile(R/'out/pachet-brevo.zip') as z:
 assert 'assets/chenare-ambient-produs.gif' in z.namelist()
 assert z.testzip() is None
print(f'OK: {len(p.images)} imagini HTTPS cu alt; {len(p.links)} linkuri; UTM, tag-uri Brevo, buget, GIF și arhivă validate; HTML {len(s.encode())} bytes.')
