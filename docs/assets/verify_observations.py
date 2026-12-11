import base64,gzip,hashlib,json,struct
from pathlib import Path
root=Path('docs/data');m=json.loads((root/'manifest.json').read_text())
assert len(m['datasets'])==3
for r in m['datasets']:
 b=(root/r['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256']
 d=json.loads(gzip.decompress(b));assert d['shape']==r['shape'] and d['dataset']==r['key'] and d['kind']=='real_ztf_registered_difference_cube'
 p=base64.b64decode(d['pixels'],validate=True);assert len(p)==4*d['shape'][0]*d['shape'][1]*d['shape'][2]
 assert len(d['products'])==4 and len(d['times_mjd_utc'])==4 and all(t>s for s,t in zip(d['times_mjd_utc'],d['times_mjd_utc'][1:]))
 assert all(len(x['sha256'])==64 and x['source_url'].startswith('https://irsa.ipac.caltech.edu/') for x in d['products'])
 assert d['finite_fraction']>.9
 if r['key']=='pilot':assert len(d['candidates'])==4 and all(c['review']=='REJECT_EDGE_GATE' for c in d['candidates'])
print('12 archived ZTF exposures: compressed checksums, shapes and provenance verified')
