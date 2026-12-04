import re,requests,io,os
from urllib.parse import urljoin
from PIL import Image
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36','Accept-Language':'en-US,en;q=0.9'}
os.makedirs('assets/products',exist_ok=True)
for l in open('tmp_photos/list.txt'):
    if not l.strip(): continue
    slug,url=l.split()
    try:
        r=requests.get(url,headers=H,timeout=40)
        t=r.text
        m=re.search(r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\'][^>]*content=["\']([^"\']+)',t) or re.search(r'content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\']',t)
        if not m: print(slug,'NO og:image',r.status_code,len(t)); continue
        iu=urljoin(url,m.group(1).replace('&amp;','&'))
        ir=requests.get(iu,headers=H,timeout=40)
        im=Image.open(io.BytesIO(ir.content))
        if im.mode in('RGBA','LA','P'):
            im=im.convert('RGBA'); bg=Image.new('RGB',im.size,(255,255,255)); bg.paste(im,mask=im.split()[3]); im=bg
        im=im.convert('RGB'); im.thumbnail((1400,1400))
        im.save(f'assets/products/{slug}.jpg',quality=90)
        print(slug,'OK',im.size,iu[:100])
    except Exception as e:
        print(slug,'FAIL',type(e).__name__,str(e)[:100])
