"""Exploratory, paired artifact mask experiment on one previously inspected ZTF field."""
import argparse,hashlib,io,json,zipfile
from pathlib import Path
import numpy as np
from scipy.ndimage import convolve,binary_erosion,binary_dilation

def templates(times):
    q=(times-times[0])/(times[-1]-times[0]); y,x=np.mgrid[-5:6,-5:6];k=np.exp(-(x*x+y*y)/(2*1.2**2));tracks=[]
    for dy in range(-6,7,2):
        for dx in range(-6,7,2):
            if dx==dy==0:continue
            shifts=np.rint(q[:,None]*[dy,dx]).astype(int);p=np.zeros((len(q),23,23))
            for j,(a,b) in enumerate(shifts):p[j,6+a:17+a,6+b:17+b]=k
            tracks.append((dy,dx,shifts,np.linalg.norm(p),np.linalg.norm(p-p.mean(axis=0))))
    return k,tracks

def supports(cube,threshold=12):
    finite=np.isfinite(cube).all(axis=0);base=binary_erosion(finite,structure=np.ones((23,23),bool),border_value=0)
    bad=binary_dilation(np.any(np.abs(cube)>threshold,axis=0),iterations=2)
    safe=binary_erosion(finite&~bad,structure=np.ones((23,23),bool),border_value=0)
    return base,safe

def scan(cube,k,tracks,masks):
    a=np.array([convolve(np.where(np.isfinite(f),f,0),k,mode='constant') for f in cube]);b=a-a.mean(axis=0)
    best={m:(-np.inf,None) for m in masks}
    for dy,dx,shifts,n0,n1 in tracks:
        for kind,c,n in [('raw',a,n0),('projected',b,n1)]:
            z=sum(np.roll(c[j],(-s[0],-s[1]),axis=(0,1)) for j,s in enumerate(shifts))/n
            for name,mask in masks.items():
                if not name.startswith(kind):continue
                zz=np.where(mask,z,-np.inf);y,x=np.unravel_index(np.argmax(zz),zz.shape)
                if zz[y,x]>best[name][0]:best[name]=(float(zz[y,x]),[int(y),int(x),dy,dx])
    return best

def run(artifact,out):
    with zipfile.ZipFile(artifact) as z:data=z.read('real_cube.npz')
    with np.load(io.BytesIO(data),allow_pickle=False) as d:cube=d['cube'].copy();times=d['times']
    for j in range(len(cube)):
        m=np.nanmedian(cube[j]);s=1.4826*np.nanmedian(np.abs(cube[j]-m));cube[j]=(cube[j]-m)/s
    k,tracks=templates(times);base,safe=supports(cube);masks={'raw_full':base,'projected_full':base,'raw_masked':safe,'projected_masked':safe}
    if safe.sum()<100:raise ValueError('insufficient support')
    null=scan(cube,k,tracks,masks);rng=np.random.default_rng(20261212);coords=np.argwhere(base);choices=[]
    for radius in (2,4,6):
        pool=[t for t in tracks if max(abs(t[0]),abs(t[1]))==radius]
        for _ in range(32):
            y,x=coords[rng.integers(len(coords))];tr=pool[rng.integers(len(pool))];choices.append((int(y),int(x),tr,radius))
    rows=[]
    for amp in (1,2,4,8):
        for idx,(y,x,tr,radius) in enumerate(choices):
            dy,dx,shifts,_,_=tr;d=cube.copy()
            for j,(a,b) in enumerate(shifts):d[j,y+a-5:y+a+6,x+b-5:x+b+6]+=amp*k
            for name,(score,t) in scan(d,k,tracks,masks).items():
                yy,xx,ddy,ddx=t;eligible=bool(masks[name][y,x]);near=np.hypot(yy-y,xx-x)<=2 and np.hypot(yy+ddy-y-dy,xx+ddx-x-dx)<=3
                rows.append({'method':name,'amplitude':amp,'trial':idx,'radius':radius,'eligible':eligible,'in_common_mask':bool(safe[y,x]),'recovered':bool(eligible and near and score>null[name][0])})
        print('completed amplitude',amp,flush=True)
    summary=[]
    for amp in (1,2,4,8):
        for name in masks:
            r=[x for x in rows if x['amplitude']==amp and x['method']==name];common=[x for x in r if x['in_common_mask']];summary.append({'method':name,'amplitude':amp,'trials':len(r),'eligible':sum(x['eligible'] for x in r),'recovered_all':sum(x['recovered'] for x in r),'common_trials':len(common),'common_recovered':sum(x['recovered'] for x in common)})
    result={'evidence':'EXPLORATORY_FIXED_MASK_ON_ONE_REAL_FIELD','cube_sha256':hashlib.sha256(data).hexdigest(),'mask_threshold_mad_units':12,'dilation_iterations':2,'full_centers':int(base.sum()),'masked_centers':int(safe.sum()),'retained_fraction':float(safe.sum()/base.sum()),'null_maxima':{k:v[0] for k,v in null.items()},'summary':summary,'rows':rows,'warning':'Mask derived before injection from previously inspected field; same original field determines null maxima. Fixed mask is optimistic; full end-to-end injection must recompute masks. Not calibrated false-alert rates, no discovery.'}
    Path(out).write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('artifact');p.add_argument('--out',required=True);a=p.parse_args();run(a.artifact,a.out)
