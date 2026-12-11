"""Paired raw vs stationary-nuisance-projected matched filters on one archived cube.
Exploratory, not a blind survey or a calibrated false-positive probability.
"""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from scipy.ndimage import convolve, binary_erosion

def templates(times):
    q=(times-times[0])/(times[-1]-times[0]); r=5
    y,x=np.mgrid[-r:r+1,-r:r+1]; k=np.exp(-(x*x+y*y)/(2*1.2**2))
    tracks=[]
    for dy in range(-6,7,2):
        for dx in range(-6,7,2):
            if dx==dy==0: continue
            shifts=np.rint(q[:,None]*[dy,dx]).astype(int)
            p=np.zeros((len(q),23,23))
            for j,(a,b) in enumerate(shifts): p[j,11+a-r:12+a+r,11+b-r:12+b+r]=k
            raw=np.linalg.norm(p); proj=np.linalg.norm(p-p.mean(axis=0))
            if proj>1e-10: tracks.append((dy,dx,shifts,raw,proj))
    return k,tracks

def scan(cube,k,tracks,valid):
    a=np.where(np.isfinite(cube),cube,0.)
    a=np.array([convolve(f,k,mode='constant') for f in a]); b=a-a.mean(axis=0)
    best=[(-np.inf,None),(-np.inf,None)]
    for dy,dx,shifts,n0,n1 in tracks:
        for i,(c,n) in enumerate(((a,n0),(b,n1))):
            z=sum(np.roll(c[j],(-s[0],-s[1]),axis=(0,1)) for j,s in enumerate(shifts))/n
            z=np.where(valid,z,-np.inf); y,x=np.unravel_index(np.argmax(z),z.shape)
            if z[y,x]>best[i][0]: best[i]=(float(z[y,x]),[int(y),int(x),dy,dx])
    return best

def run(artifact,out):
    with zipfile.ZipFile(artifact) as z: data=z.read('real_cube.npz')
    with np.load(io.BytesIO(data),allow_pickle=False) as d: cube=d['cube']; times=d['times']
    if cube.ndim!=3 or len(times)!=len(cube) or np.any(np.diff(times)<=0): raise ValueError('bad cube')
    for j in range(len(cube)):
        med=np.nanmedian(cube[j]); scale=1.4826*np.nanmedian(np.abs(cube[j]-med))
        if not np.isfinite(scale) or scale<=0: raise ValueError('invalid noise')
        cube[j]=(cube[j]-med)/scale
    k,tracks=templates(times); valid=binary_erosion(np.isfinite(cube).all(axis=0),structure=np.ones((23,23),bool),border_value=0)
    if valid.sum()<100: raise ValueError('insufficient common support')
    null=scan(cube,k,tracks,valid); rng=np.random.default_rng(6112026); coords=np.argwhere(valid)
    choices=[]
    for radius in (2,4,6):
        pool=[t for t in tracks if max(abs(t[0]),abs(t[1]))==radius]
        for j in range(8):
            y,x=coords[rng.integers(len(coords))]; tr=pool[rng.integers(len(pool))]; choices.append((int(y),int(x),tr,radius))
    rows=[]
    for amp in (1,2,4,8):
        for idx,(y,x,tr,radius) in enumerate(choices):
            dy,dx,shifts,raw,proj=tr; d=cube.copy()
            for j,(a,b) in enumerate(shifts): d[j,y+a-5:y+a+6,x+b-5:x+b+6]+=amp*k
            found=scan(d,k,tracks,valid)
            for m,(score,t) in enumerate(found):
                yy,xx,ddy,ddx=t
                near=np.hypot(yy-y,xx-x)<=2 and np.hypot(yy+ddy-y-dy,xx+ddx-x-dx)<=3
                rows.append(dict(method=('raw','projected')[m],amplitude=amp,trial=idx,radius=radius,retained_template_norm=proj/raw,score=score,null_peak=null[m][0],recovered=bool(near and score>null[m][0])))
    summary=[]
    for amp in (1,2,4,8):
        for m in ('raw','projected'):
            r=[r for r in rows if r['method']==m and r['amplitude']==amp]; summary.append(dict(method=m,amplitude=amp,n=len(r),recovered=sum(r['recovered'] for r in r)))
    result=dict(evidence='EXPLORATORY_INJECTION_ON_ONE_REAL_FIELD',cube_sha256=hashlib.sha256(data).hexdigest(),baseline_days=float(times[-1]-times[0]),valid_centers=int(valid.sum()),velocity_trials=len(tracks),null_maxima={m:null[i][0] for i,m in enumerate(('raw','projected'))},template_throughput_by_endpoint=[dict(dy=t[0],dx=t[1],norm_ratio=t[4]/t[3]) for t in tracks],summary=summary,rows=rows,limitations='Same field sets each null maximum and hosts injections; repeated positions; not independent false-alarm calibration. Integer-shift Gaussian templates, normalized registered pixels, no native masks or covariance. No discovery.')
    Path(out).write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:result[k] for k in ('valid_centers','velocity_trials','null_maxima','summary')},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('artifact');p.add_argument('--out',required=True);a=p.parse_args();run(a.artifact,a.out)
