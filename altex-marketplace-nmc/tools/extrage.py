import re,html,json,sys,glob,os
def clean(x): return html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x))).strip()
out=[]
for f in sorted(glob.glob(sys.argv[1]+'/*.html')):
    s=open(f,encoding='utf8',errors='ignore').read()
    i=s.find('<h1 class="title page-title'); b=s[i:]
    d={'slug':os.path.basename(f)[:-5]}
    d['name']=clean(re.search(r'<h1[^>]*>(.*?)</h1>',b,re.S).group(1))
    m=re.search(r'product-model"><b>(?:Model|Cod produs):</b>\s*<span>(.*?)</span>',s,re.S); d['model']=clean(m.group(1)) if m else ''
    for k,pat in [('price',r'class="product-price(?:-new)?">([\d.,]+)'),('old',r'class="product-price-old">([\d.,]+)'),('notax',r'F(?:ă|a)r(?:ă|a) TVA:\s*([\d.,]+)')]:
        m=re.search(pat,b); d[k]=m.group(1) if m else ''
    st=re.search(r'product-stock ([\w-]+)"><b>.*?</b>\s*<span>(.*?)</span>',s,re.S); d['stock']=clean(st.group(2)) if st else ''
    for k in ['product-manufacturer','product-sku','product-upc','product-ean','product-weight','product-dimensions']:
        m=re.search(k+r'"><b>(.*?)</b>\s*<span>(.*?)</span>',s,re.S)
        if m: d[k]=clean(m.group(2))
    k=s.find('class="swiper main-image"'); seg=s[k:k+40000]
    d['imgs']=list(dict.fromkeys(re.findall(r'data-largeimg="(https://[^"]+)"',seg) or re.findall(r'<img[^>]+?src="(https://[^"]+)"',seg[:8000])))
    # attributes table
    j=s.find('product_tab_attribute') ; 
    tabs=re.findall(r'<td[^>]*>(.*?)</td>\s*<td[^>]*>(.*?)</td>',s[s.find('table-bordered'):s.find('table-bordered')+8000],re.S) if 'table-bordered' in s else []
    d['attr']=[(clean(a),clean(c)) for a,c in tabs]
    m=re.search(r'class="product_tabs.*?tab-content">(.*?)</div>\s*</div>\s*</div>',s,re.S)
    dm=re.search(r'<div class="block-content block-description"[^>]*>(.*?)</div>',s,re.S) or re.search(r'id="product_tabs-[^"]*-0"[^>]*>(.*?)</div>',s,re.S)
    d['desc']=clean(dm.group(1))[:3000] if dm else ''
    bc=s.find('class="breadcrumb"'); d['bc']=[clean(x) for x in re.findall(r'<a[^>]*>(.*?)</a>',s[bc:bc+3000],re.S)]
    out.append(d)
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
