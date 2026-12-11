"""FT-04: exploratory temporal holdout on previously inspected real ZTF fields."""
import argparse,base64,gzip,hashlib,json
from pathlib import Path
import numpy as np
from scipy.ndimage import convolve,binary_erosion,binary_dilation,shift

def robust(a):
    finite=np.isfinite(a)
    med=np.median(a[finite]); scale=1.4826*np.median(np.abs(a[finite]-med))
    if not np.isfinite(scale) or scale<=0:raise ValueError('invalid robust scale')
    return (a-med)/scale

def load(path,record):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=record['sha256']:raise ValueError('bundle hash')
    d=json.loads(gzip.decompress(raw));assert d['kind']=='real_ztf_registered_difference_cube'
    a=np.frombuffer(base64.b64decode(d['pixels']),dtype='<f4').reshape(d['shape']).astype(float)
    return d,a,np.asarray(d['times_mjd_utc'])

def matched(cube):
    yy,xx=np.mgrid[-5:6,-5:6];k=np.exp(-(xx**2+yy**2)/(2*1.2**2));k/=np.linalg.norm(k)
    return np.array([robust(convolve(np.nan_to_num(robust(a),nan=0),k,mode='constant')) for a in cube])

def scan(cube,times):
    assert cube.shape[0]==4 and np.all(np.diff(times)>0)
    a=matched(cube)
    finite=np.isfinite(cube).all(axis=0)
    base=binary_erosion(finite,structure=np.ones((23,23),bool))
    bad=binary_dilation(np.any(np.abs(np.array([robust(c) for c in cube[:3]]))>12,axis=0),iterations=2)
    safe=binary_erosion(finite&~bad,structure=np.ones((23,23),bool))
    q=(times-times[0])/(times[-1]-times[0]);out=[]
    for name,mask in [('full',base),('training_mask',safe)]:
        if mask.sum()<100:
            out.append(dict(domain=name,status='INSUFFICIENT_SUPPORT',centres=int(mask.sum())));continue
        best={}
        for dy in range(-6,7,2):
            for dx in range(-6,7,2):
                aligned=np.array([shift(a[i],(-q[i]*dy,-q[i]*dx),order=1,mode='constant',cval=np.nan,prefilter=False) for i in range(4)])
                score=np.sum(aligned[:3],axis=0)/np.sqrt(3)
                score=np.where(mask,score,-np.inf)
                y,x=np.unravel_index(np.argmax(score),score.shape)
                category='stationary' if dx==dy==0 else 'moving'
                if category not in best or score[y,x]>best[category]['training_score']:
                    held=float(aligned[3,y,x]);distribution=aligned[3][mask]
                    assert np.isfinite(held) and np.isfinite(distribution).all()
                    best[category]={'x':int(x),'y':int(y),'dx_total_px':dx,'dy_total_px':dy,'training_score':float(score[y,x]),'epoch_scores':[float(v) for v in aligned[:,y,x]],'heldout_score':held,'heldout_spatial_fraction_at_or_above':float(np.mean(distribution>=held)),'heldout_positive':bool(held>0)}
        out.append(dict(domain=name,status='OK',centres=int(mask.sum()),retained_fraction=float(mask.sum()/base.sum()),tracks=best))
    return out

def main(root,out):
    manifest=json.loads((root/'manifest.json').read_text());rows=[]
    for r in manifest['datasets']:
        d,a,t=load(root/r['path'],r)
        rows.append({'dataset':r['key'],'label':d['label'],'source_sha256':r['sha256'],'baseline_min':float((t[-1]-t[0])*1440),'heldout_mjd':float(t[-1]),'domains':scan(a,t)})
    report={'evidence':'EXPLORATORY_REAL_TEMPORAL_HOLDOUT','fields':rows,'warning':'Previously inspected fields; no independent discovery claim. First three epochs select location and velocity; fourth intensity is used only for diagnostic scoring, with its finite support known. Spatial fractions are descriptive and not false-alert probabilities. Fixed Gaussian template and integer endpoint grid; correlated pixels, subtraction residuals and missing native variance/masks remain limitations.'}
    out.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');print('RESEARCH_RESULT '+json.dumps(report,separators=(',',':'),allow_nan=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('docs/data'));p.add_argument('--out',type=Path,required=True);a=p.parse_args();main(a.data,a.out)
