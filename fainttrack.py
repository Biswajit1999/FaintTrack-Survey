import argparse, csv, hashlib, json
from pathlib import Path
import numpy as np
from scipy.ndimage import shift, gaussian_filter, maximum_filter
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
from reproject import reproject_interp

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1048576),b''): h.update(chunk)
    return h.hexdigest()

def save_cube(path, cube, times, header, provenance):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(path,cube=cube,times=times,header=header.tostring(),
                        provenance=json.dumps(provenance))

def ingest(manifest,out,hdu=0):
    manifest=Path(manifest)
    with manifest.open() as f: rows=list(csv.DictReader(f))
    rows.sort(key=lambda r:float(r['mjd']))
    if len(rows)<4: raise ValueError('Need at least four epochs')
    frames=[]; times=[]; prov=[]
    for r in rows:
        p=Path(r['path'])
        if not p.is_absolute(): p=manifest.parent/p
        with fits.open(p,memmap=False) as hd:
            a=np.asarray(hd[hdu].data,dtype=float)
            w=WCS(hd[hdu].header).celestial
        if a.ndim!=2 or not w.has_celestial: raise ValueError('Require 2D celestial WCS')
        if not frames: ref=w; shape=a.shape
        b,foot=reproject_interp((a,w),ref,shape_out=shape)
        b[foot<0.99]=np.nan
        frames.append(b); times.append(float(r['mjd']))
        prov.append(dict(path=str(p),sha256=sha(p),mjd=float(r['mjd']),source_url=r['source_url']))
    save_cube(out,np.array(frames),np.array(times),ref.to_header(),prov)

def normalize(cube):
    result=[]
    for a in cube:
        m=np.nanmedian(a); s=1.4826*np.nanmedian(np.abs(a-m))
        if not np.isfinite(s) or s<=0: raise ValueError('Invalid robust noise')
        result.append((a-m)/s)
    return np.array(result)

def stack(cube,times,vx,vy,psf=1.2):
    # vx,vy are reference-grid pixels/day; t0 is first exposure.
    total=np.zeros(cube.shape[1:]); count=np.zeros_like(total)
    for a,dt in zip(cube,times-times[0]):
        valid=np.isfinite(a)
        val=shift(np.where(valid,a,0.),(-vy*dt,-vx*dt),order=1,mode='constant',cval=0,prefilter=False)
        weight=shift(valid.astype(float),(-vy*dt,-vx*dt),order=1,mode='constant',cval=0,prefilter=False)
        good=weight>0.999
        total+=np.where(good,val,0); count+=good
    # Require all epochs, including a conservative PSF support margin.
    full=count==len(cube)
    filtered=gaussian_filter(total,psf,mode='constant')
    support=gaussian_filter(full.astype(float),psf,mode='constant')>0.999
    # Normalize against robust background for ranking, not a Gaussian p-value.
    v=filtered[support]
    if len(v)<30: return np.full_like(total,-np.inf)
    med=np.median(v); scale=1.4826*np.median(np.abs(v-med))
    if scale<=0: return np.full_like(total,-np.inf)
    return np.where(support,(filtered-med)/scale,-np.inf)

def scan(cube,times,vmax,step,threshold=5,limit=100,psf=1.2):
    if vmax<=0 or step<=0 or psf<=0 or limit<1: raise ValueError('Invalid grid')
    n=int(np.ceil(vmax/step))
    if (2*n+1)**2>10000: raise ValueError('Grid too large for reference implementation')
    grid=np.linspace(-vmax,vmax,2*n+1)
    hits=[]; peak=-np.inf
    for vy in grid:
        for vx in grid:
            if np.hypot(vx,vy)<step/2: continue
            s=stack(cube,times,vx,vy,psf)
            peak=max(peak,float(np.max(s)))
            ys,xs=np.where((s>=threshold)&(s==maximum_filter(s,size=5)))
            for y,x in zip(ys,xs): hits.append((float(s[y,x]),int(x),int(y),float(vx),float(vy)))
    hits.sort(reverse=True); selected=[]
    span=times[-1]-times[0]
    for h in hits:
        _,x,y,vx,vy=h
        def same(q):
            dx=x-q[1]; dy=y-q[2]
            return max(np.hypot(dx,dy),np.hypot(dx+(vx-q[3])*span,dy+(vy-q[4])*span))<3
        if not any(same(q) for q in selected): selected.append(h)
        if len(selected)>=limit: break
    return selected,peak

def search(path,out,vmax=4,step=.5,threshold=5,controls=3,seed=42):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    with np.load(path,allow_pickle=False) as d:
        cube=normalize(d['cube']); times=d['times']; header=fits.Header.fromstring(str(d['header']),sep='')
        provenance=json.loads(str(d['provenance']))
    if cube.ndim!=3 or len(times)!=len(cube) or len(times)<4 or not np.all(np.isfinite(times)) or not np.all(np.diff(times)>0):
        raise ValueError('Need >=4 strictly increasing finite times')
    w=WCS(header).celestial
    hits,peak=scan(cube,times,vmax,step,threshold)
    rng=np.random.default_rng(seed); null=[]
    for _ in range(controls):
        perm=rng.permutation(len(cube))
        if np.array_equal(perm,np.arange(len(cube))): perm=np.roll(perm,1)
        _,p=scan(cube[perm],times,vmax,step,threshold,limit=1); null.append(p if np.isfinite(p) else None)
    with (out/'candidates.csv').open('w',newline='') as f:
        wr=csv.writer(f); wr.writerow(['id','score','x','y','vx_pix_day','vy_pix_day','ra_deg','dec_deg','mjd','status'])
        for i,(score,x,y,vx,vy) in enumerate(hits):
            ra,dec=w.pixel_to_world_values(x,y)
            wr.writerow([i,score,x,y,vx,vy,ra,dec,times[0],'UNREVIEWED'])
    summary=dict(input_sha256=sha(path),provenance=provenance,seed=seed,vmax=vmax,step=step,threshold=threshold,
                 candidates=len(hits),peak=peak if np.isfinite(peak) else None,permutation_maxima=null,
                 warning='Scores are not calibrated significance; controls may retain moving signal.')
    (out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,2,figsize=(9,4),layout='constrained')
    ax[0].imshow(cube[0],origin='lower',cmap='gray',vmin=-3,vmax=5); ax[0].set_title('First normalized epoch')
    if hits:
        _,x,y,vx,vy=hits[0]; s=stack(cube,times,vx,vy)
        ax[1].imshow(np.where(np.isfinite(s),s,np.nan),origin='lower',cmap='magma',vmin=0,vmax=max(5,hits[0][0]))
        ax[1].plot(x,y,'c+',ms=12); ax[1].set_title('Top trial: aligned score')
    else: ax[1].text(.5,.5,'No candidates',ha='center',transform=ax[1].transAxes)
    fig.savefig(out/'diagnostics.png',dpi=160); plt.close(fig)
    return hits

def synthetic(seed=42,amplitude=4.0):
    rng=np.random.default_rng(seed); times=60000.+np.arange(6)*.5
    y,x=np.indices((64,64)); x0,y0,vx,vy=25,32,2.,-1.
    cube=[]
    for dt in times-times[0]:
        signal=amplitude*np.exp(-((x-x0-vx*dt)**2+(y-y0-vy*dt)**2)/(2*1.2**2))
        cube.append(rng.normal(size=x.shape)+signal)
    w=WCS(naxis=2); w.wcs.crpix=[32,32]; w.wcs.cdelt=[-1/3600,1/3600]
    w.wcs.crval=[120,10]; w.wcs.ctype=['RA---TAN','DEC--TAN']
    return np.array(cube),times,w.to_header(),dict(x=x0,y=y0,vx=vx,vy=vy,amplitude=amplitude,seed=seed)

def demo(out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    cube,times,header,truth=synthetic()
    save_cube(out/'synthetic.npz',cube,times,header,[dict(type='SYNTHETIC',seed=42)])
    (out/'truth.json').write_text(json.dumps(truth,indent=2))
    search(out/'synthetic.npz',out,4,.5,5,3)

def match(candidates,ephemerides,out,radius=3,time_tol=1e-4):
    with open(ephemerides) as f: eph=list(csv.DictReader(f))
    with open(candidates) as f: rows=list(csv.DictReader(f))
    with open(out,'w',newline='') as f:
        wr=csv.writer(f); wr.writerow(['candidate_id','object_id','separation_arcsec','status'])
        for r in rows:
            c=SkyCoord(float(r['ra_deg'])*u.deg,float(r['dec_deg'])*u.deg)
            eligible=[e for e in eph if abs(float(e['mjd'])-float(r['mjd']))<=time_tol]
            if not eligible: wr.writerow([r['id'],'','','NO_EPOCH_COVERAGE']); continue
            found=[]
            for e in eligible:
                sep=c.separation(SkyCoord(float(e['ra_deg'])*u.deg,float(e['dec_deg'])*u.deg)).arcsec
                if sep<=radius: found.append((sep,e['object_id']))
            if not found: wr.writerow([r['id'],'','','NO_MATCH_IN_SUPPLIED_LIST'])
            for sep,obj in sorted(found): wr.writerow([r['id'],obj,sep,'POSITIONAL_MATCH_ONLY'])

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True)
    d=sub.add_parser('demo'); d.add_argument('--out',default='runs/demo')
    i=sub.add_parser('ingest'); i.add_argument('manifest'); i.add_argument('--out',required=True); i.add_argument('--hdu',type=int,default=0)
    s=sub.add_parser('search'); s.add_argument('cube'); s.add_argument('--out',required=True)
    for name,default in [('vmax',4.),('step',.5),('threshold',5.)]: s.add_argument('--'+name,type=float,default=default)
    s.add_argument('--controls',type=int,default=3)
    m=sub.add_parser('match'); m.add_argument('candidates'); m.add_argument('ephemerides'); m.add_argument('--out',required=True); m.add_argument('--radius',type=float,default=3.)
    a=p.parse_args()
    if a.cmd=='demo': demo(a.out)
    elif a.cmd=='ingest': ingest(a.manifest,a.out,a.hdu)
    elif a.cmd=='search': search(a.cube,a.out,a.vmax,a.step,a.threshold,a.controls)
    else: match(a.candidates,a.ephemerides,a.out,a.radius)
if __name__=='__main__': main()
