"""FT-03: frozen independent field-night transfer pilot. Not a calibrated survey FAP."""
import argparse,hashlib,json
from pathlib import Path
from urllib.parse import urlencode
import numpy as np
from astropy.time import Time
from reproject import reproject_interp
from ztf_archive import query_url,read_bounded,parse_metadata
from real_image_pilot import select_windows,read_cutout
from fainttrack import normalize,save_cube
from artifact_mask_benchmark import templates,supports,scan
# Published field centers and UTC dates (MNRAS 505,1254, Appendix A).
# Offset both axes by +0.25 deg before querying to avoid the nominal focal-plane center.
FIELDS=(
 ('cal','2018-11-15',728,295.6518,40.55),
 ('cal','2018-11-19',799,291.0910,54.95),
 ('cal','2018-12-04',411,107.1700,-2.65),
 ('test','2018-12-09',770,332.1016,47.75),
 ('test','2018-12-12',308,100.7741,-17.05),
 ('test','2018-12-17',512,92.5688,11.75),
)
METHODS=('raw_full','raw_masked','projected_masked')
def masks_for(cube):
    base,safe=supports(cube,threshold=12)
    return {'raw_full':base,'raw_masked':safe,'projected_masked':safe}
def prepare(field,folder):
    split,date,fid,ra,dec=field;ra+=.25;dec+=.25
    folder.mkdir(parents=True,exist_ok=True)
    start=Time(date,scale='utc').jd
    url=query_url(ra,dec,start,start+1,'zr')
    raw=read_bounded(url);(folder/'metadata.csv').write_bytes(raw)
    rows,rejected=parse_metadata(raw)
    rows=[r for r in rows if r['field']==fid and start<=r['mjd_mid']+2400000.5<start+1]
    windows=select_windows(rows,min_span=.04,max_span=.5)
    record={'split':split,'date':date,'field':fid,'ra':ra,'dec':dec,'query':url,'metadata_sha256':hashlib.sha256(raw).hexdigest(),'n_rows':len(rows),'n_windows':len(windows),'rejected_rows':rejected}
    (folder/'selection.json').write_text(json.dumps(record,indent=2))
    if not windows: raise ValueError('no eligible four-epoch window')
    # Choose first metadata-ranked window only; never replace based on pixel outcomes.
    group=windows[0];frames=[];wcs=[];provenance=[]
    for r in group:
        cut=r['difference_url']+'?'+urlencode({'center':f'{ra:.8f},{dec:.8f}','size':'100arcsec','gzip':'false'})
        data=read_bounded(cut,12_000_000);a,w=read_cutout(data);name=r['product_id']+'.fits'
        (folder/name).write_bytes(data);frames.append(a);wcs.append(w)
        provenance.append({'product_id':r['product_id'],'source_url':cut,'sha256':hashlib.sha256(data).hexdigest(),'mjd':r['mjd_mid'],'file':name})
    aligned=[]
    for a,w in zip(frames,wcs):
        b,foot=reproject_interp((a,w),wcs[0],shape_out=frames[0].shape);b[foot<.99]=np.nan;aligned.append(b)
    a=np.asarray(aligned);t=np.array([r['mjd'] for r in provenance])
    if min(a.shape[1:])<48 or np.mean(np.isfinite(a).all(axis=0))<.8:raise ValueError('insufficient common pixels')
    save_cube(folder/'cube.npz',a,t,wcs[0].to_header(),provenance)
    cube=normalize(a);k,tracks=templates(t);masks=masks_for(cube)
    if min(m.sum() for m in masks.values())<100:raise ValueError('insufficient searchable centers')
    maxima=scan(cube,k,tracks,masks)
    record.update(status='ACQUIRED',cube_sha256=hashlib.sha256((folder/'cube.npz').read_bytes()).hexdigest(),centers={m:int(v.sum()) for m,v in masks.items()},maxima={m:float(v[0]) for m,v in maxima.items()},products=provenance,baseline_days=float(t[-1]-t[0]))
    return record,cube,t
def calibration(records):
    valid=[r for r in records if r['split']=='cal' and r['status']=='ACQUIRED']
    if len(valid)<2:return None
    return {'n':len(valid),'thresholds':{m:max(r['maxima'][m] for r in valid) for m in METHODS},'min_rank_p':1/(len(valid)+1)}
def inject_evaluate(cube,t,thresholds,seed):
    k,tracks=templates(t);base=masks_for(cube)['raw_full'];coords=np.argwhere(base);rng=np.random.default_rng(seed)
    choices=[]
    for radius in (2,4,6):
        pool=[tr for tr in tracks if max(abs(tr[0]),abs(tr[1]))==radius]
        for _ in range(4):
            y,x=coords[rng.integers(len(coords))];choices.append((int(y),int(x),pool[rng.integers(len(pool))]))
    rows=[]
    for amp in (2,4):
        for i,(y,x,tr) in enumerate(choices):
            dy,dx,shifts,_,_=tr;a=cube.copy()
            for j,(sy,sx) in enumerate(shifts):a[j,y+sy-5:y+sy+6,x+sx-5:x+sx+6]+=amp*k
            # End-to-end artifact mask is rebuilt after injection, unlike FT-02.
            masks=masks_for(a);best=scan(a,k,tracks,{m:v for m,v in masks.items() if v.any()})
            for m in METHODS:
                eligible=bool(masks[m][y,x]);hit=False;score=None
                if m in best:
                    score,peak=best[m];yy,xx,ddy,ddx=peak
                    hit=eligible and score>thresholds[m] and np.hypot(yy-y,xx-x)<=2 and np.hypot(yy+ddy-y-dy,xx+ddx-x-dx)<=3
                rows.append({'method':m,'amplitude':amp,'trial':i,'eligible':eligible,'recovered':bool(hit),'score':score})
    return rows
def run(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);records=[];data={}
    for i,field in enumerate(FIELDS):
        split,date,fid,ra,dec=field;folder=out/f'{date}-{fid}'
        try:
            rec,c,t=prepare(field,folder);data[i]=(c,t)
        except Exception as e:
            rec={'split':split,'date':date,'field':fid,'status':'FAILED','error':str(e)[:500]}
        records.append(rec);print('FT03_FIELD '+json.dumps(rec,allow_nan=False),flush=True)
    cal=calibration(records);trials=[]
    if cal:
        for i,rec in enumerate(records):
            if rec['split']!='test' or rec['status']!='ACQUIRED':continue
            rec['background_exceedances']={m:rec['maxima'][m]>cal['thresholds'][m] for m in METHODS}
            for r in inject_evaluate(*data[i],cal['thresholds'],20261211+i):trials.append({'date':rec['date'],'field':rec['field'],**r})
    summary=[]
    for amp in (2,4):
        for m in METHODS:
            rr=[r for r in trials if r['amplitude']==amp and r['method']==m]
            summary.append({'amplitude':amp,'method':m,'trials':len(rr),'eligible':sum(r['eligible'] for r in rr),'recovered':sum(r['recovered'] for r in rr)})
    report={'evidence':'EXTERNAL_FIELD_NIGHT_PILOT','records':records,'calibration':cal,'summary':summary,'trials':trials,'warning':'At most three calibration nights; rank resolution >=0.25. Real un-injected background maxima may include astrophysical sources, not labeled false alerts. No survey FAP or confirmed object. Gaussian injections in normalized registered data, not native-detector completeness; archive masks still missing.'}
    (out/'transfer.json').write_text(json.dumps(report,indent=2,allow_nan=False))
    print('FT03_RESULT '+json.dumps({k:v for k,v in report.items() if k not in ('records','trials')},allow_nan=False))
    if cal is None or not trials:raise RuntimeError('insufficient calibration/test field-nights; preserve failures')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);a=p.parse_args();run(a.out)
