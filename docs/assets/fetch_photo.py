"""Acquire credited public photograph and verify resolution before staging locally."""
from pathlib import Path
import urllib.request, hashlib, base64, json, io, sys
from PIL import Image
url=sys.argv[1]
req=urllib.request.Request(url,headers={'User-Agent':'Scientific research website asset validation/1.0 (public GitHub project)'})
with urllib.request.urlopen(req,timeout=40) as f:
    raw=f.read(8_000_001)
if len(raw)>8_000_000:raise ValueError('asset exceeds cap')
with Image.open(io.BytesIO(raw)) as im:
    im.verify()
with Image.open(io.BytesIO(raw)) as im:
    w,h=im.size
    if w<1600 or h<400:raise ValueError(f'insufficient resolution {w}x{h}')
    im=im.convert('RGB')
    im.thumbnail((2400,1200),Image.Resampling.LANCZOS)
    out=Path('photo-cache');out.mkdir(exist_ok=True)
    p=out/'hero-hd.webp';im.save(p,'WEBP',quality=85,method=6)
    b=p.read_bytes()
    (out/'provenance.json').write_text(json.dumps({'url':url,'source_size':[w,h],'output_size':list(im.size),'source_sha256':hashlib.sha256(raw).hexdigest(),'webp_sha256':hashlib.sha256(b).hexdigest()},indent=2))
    print('PHOTO_INFO '+(out/'provenance.json').read_text().replace('\n',' '))
    enc=base64.b64encode(b).decode()
    for i in range(0,len(enc),4096):print('PHOTO_CHUNK '+str(i//4096)+' '+enc[i:i+4096])
    print('PHOTO_DONE '+str(len(enc)))
