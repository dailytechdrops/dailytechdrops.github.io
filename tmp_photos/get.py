import re,requests,io,os,json
from urllib.parse import urljoin
from PIL import Image
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36','Accept-Language':'en-US,en;q=0.9'}
def cands(url):
    out=[]
    u=url.split('?')[0].rstrip('/')
    if '/products/' in u:
        try:
            j=requests.get(u+'.json',headers=H,timeout=30).json()
            for i in j['product']['images'][:4]: out.append(i['src'])
        except Exception: pass
    t=requests.get(url,headers=H,timeout=40).text
    for m in re.finditer(r'<script[^>]+ld\+json[^>]*>(.*?)</script>',t,re.S):
        try: d=json.loads(m.group(1))
        except Exception: continue
        def walk(x):
            if isinstance(x,dict):
                if 'image' in x:
                    v=x['image']; v=v if isinstance(v,list) else [v]
                    for s in v:
                        if isinstance(s,dict): s=s.get('url')
                        if isinstance(s,str): out.append(s)
                for y in x.values(): walk(y)
            elif isinstance(x,list):
                for y in x: walk(y)
        walk(d)
    for m in re.finditer(r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\'][^>]*content=["\']([^"\']+)',t): out.append(m.group(1))
    return [urljoin(url,c.replace('&amp;','&')) for c in out]
for l in open('tmp_photos/list.txt'):
    if not l.strip(): continue
    parts=l.split(); slug,url=parts[0],parts[1]; mode=parts[2] if len(parts)>2 else '0'
    try:
        cs=cands(url); print(slug,len(cs),cs[:3])
        best=None
        if mode=='P':
            os.makedirs('tmp_photos/preview',exist_ok=True)
            for k,c in enumerate(cs[:6]):
                try:
                    im=Image.open(io.BytesIO(requests.get(c,headers=H,timeout=40).content)).convert('RGB'); im.thumbnail((700,700)); im.save(f'tmp_photos/preview/{slug}-{k}.jpg',quality=80)
                except Exception as e: print('skip',k,e)
            continue
        cs=cs[int(mode):]
        for c in cs[:1]:
            try:
                im=Image.open(io.BytesIO(requests.get(c,headers=H,timeout=40).content))
            except Exception: continue
            print('  ',im.size,c[:90])
            if best is None or im.size[0]*im.size[1]>best.size[0]*best.size[1]: best=im
        if not best: print(slug,'NONE'); continue
        im=best
        if im.mode in('RGBA','LA','P'):
            im=im.convert('RGBA'); bg=Image.new('RGB',im.size,(255,255,255)); bg.paste(im,mask=im.split()[3]); im=bg
        im=im.convert('RGB'); im.thumbnail((1400,1400)); im.save(f'assets/products/{slug}.jpg',quality=90)
        print(slug,'OK',im.size)
    except Exception as e: print(slug,'FAIL',type(e).__name__,str(e)[:100])
