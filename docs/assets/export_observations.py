"""Build loss-limited browser assets from archived real ZTF cubes, not synthetic data."""
import argparse,base64,csv,gzip,hashlib,io,json
from pathlib import Path
import numpy as np
import zipfile
SOURCES={
 'pilot':(16496099924,48734634014,'3a443c4a44cc773d2cc261f6d99ad52df8166b6da8bc9d440e46f1709c31a8b7','real_cube.npz','2019-05-29 / field 535'),
 'field728':(16534931343,48804537718,'ef0242546cb34e66fb674512f98b1331bb2475f99ca9430491f1125842eb2ae0','2018-11-15-728/cube.npz','2018-11-15 / field 728'),
 'field770':(16534931343,48804537718,'ef0242546cb34e66fb674512f98b1331bb2475f99ca9430491f1125842eb2ae0','2018-12-09-770/cube.npz','2018-12-09 / field 770')}
def sha(b):return hashlib.sha256(b).hexdigest()
def run(archive,key,out):
 aid,rid,expected,member,label=SOURCES[key];raw=Path(archive).read_bytes()
 if sha(raw)!=expected:raise ValueError('artifact checksum mismatch')
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  data=z.read(member)
  if key=='pilot':
   summary=json.loads(z.read('search/summary.json'));assert sha(data)==summary['input_sha256']
   candidates=list(csv.DictReader(io.StringIO(z.read('search/candidates.csv').decode())))
   # These were later rejected by the retrospective edge gate.
   for c in candidates:c['review']='REJECT_EDGE_GATE'
  else:
   report=json.loads(z.read('transfer.json'));fid=int(key[5:]);r=next(r for r in report['records'] if r['field']==fid and r['status']=='ACQUIRED')
   assert sha(data)==r['cube_sha256'];candidates=[]
  with np.load(io.BytesIO(data),allow_pickle=False) as a:
   cube=np.asarray(a['cube'],dtype='<f4');times=a['times'].tolist();prov=json.loads(str(a['provenance']));header=str(a['header'])
  assert cube.ndim==3 and cube.shape[0]==len(times)==len(prov)==4 and np.all(np.diff(times)>0)
  assert np.allclose(times,[p['mjd'] for p in prov],atol=1e-8,rtol=0)
  # Verify every input FITS member when present, and preserve original download URLs.
  for p in prov:
   path=str(Path(member).parent/p['file'])
   assert path in z.namelist() and sha(z.read(path))==p['sha256'],path
  result={'schema':1,'kind':'real_ztf_registered_difference_cube','dataset':key,'label':label,'artifact_id':aid,'run_id':rid,'artifact_sha256':expected,'cube_sha256':sha(data),'shape':list(cube.shape),'times_mjd_utc':times,'products':prov,'wcs_header':header,'candidates':candidates,'dtype':'float32-le','pixel_encoding':'base64','pixels':base64.b64encode(cube.tobytes()).decode(),'finite_fraction':float(np.isfinite(cube).mean()),'notes':'Registered difference image values; float32 export of archived float64 cube. No new interpolation during export. Native masks/variance not included. No calibrated flux or significance.'}
 payload=json.dumps(result,separators=(',',':'),allow_nan=False).encode();packed=gzip.compress(payload,compresslevel=9,mtime=0)
 Path(out).write_bytes(packed)
 assert json.loads(gzip.decompress(packed))['shape']==list(cube.shape)
 print('EXPORT_META '+json.dumps({'file':str(out),'dataset':key,'shape':list(cube.shape),'bytes':len(packed),'sha256':sha(packed),'finite_fraction':result['finite_fraction']}))
 enc=base64.b64encode(packed).decode()
 for i in range(0,len(enc),4096): print('DATA_CHUNK '+str(i//4096)+' '+enc[i:i+4096])
 print('DATA_DONE '+str(len(enc)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('dataset',choices=SOURCES);p.add_argument('--out',required=True);a=p.parse_args();run(a.archive,a.dataset,a.out)
