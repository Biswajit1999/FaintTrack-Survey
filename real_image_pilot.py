"""Exploratory real ZTF difference cutouts and registered-background injections.

Selection uses metadata only, before examining pixels. Missing archive masks and
calibrated per-pixel variances limit all scores to exploratory diagnostics.
"""
import argparse, csv, io, json, hashlib
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlencode
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from reproject import reproject_interp
from ztf_archive import query_url, read_bounded, parse_metadata
from fainttrack import normalize, save_cube, scan, search
from photometry import wilson_interval

def select_windows(rows, n=4, min_span=.04, max_span=1.5):
    """Choose temporally spread exposures, not necessarily consecutive records."""
    groups=defaultdict(list)
    for r in rows:
        groups[(r["field"],r["ccdid"],r["qid"],r["filter"])].append(r)
    candidates=[]
    for key, group in groups.items():
        group=sorted(group,key=lambda r:(r["mjd_mid"],r["product_id"]))
        times=np.array([r["mjd_mid"] for r in group])
        for i in range(len(group)-n+1):
            j=int(np.searchsorted(times,times[i]+max_span,side="right")-1)
            if j-i<n-1 or times[j]-times[i]<min_span: continue
            span=float(times[j]-times[i])
            ids=[i]
            for k in range(1,n-1):
                lo=ids[-1]+1; hi=j-(n-1-k)
                target=times[i]+span*k/(n-1)
                ids.append(lo+int(np.argmin(np.abs(times[lo:hi+1]-target))))
            ids.append(j)
            selected=times[ids]
            if np.any(np.diff(selected)<=1e-6): continue
            uneven=float(np.std(np.diff(selected))/span)
            candidates.append((-span,uneven,key,[group[k] for k in ids]))
    candidates.sort(key=lambda x:(x[0],x[1],x[2],x[3][0]["product_id"]))
    result=[]; seen=set()
    for _,_,_,s in candidates:
        key=tuple(r["product_id"] for r in s)
        if key not in seen:
            result.append(s); seen.add(key)
    return result

def read_cutout(data):
    with fits.open(io.BytesIO(data),memmap=False) as h:
        for ext in h:
            if ext.data is None or np.ndim(ext.data)!=2: continue
            arr=np.array(ext.data,dtype=float)
            w=WCS(ext.header).celestial
            if w.has_celestial and min(arr.shape)>=32 and max(arr.shape)<=512:
                return arr,w
    raise ValueError("No bounded 2D celestial FITS image")

def inject(cube,times,truth,amplitude,sigma=1.2):
    x,y,dx,dy=truth
    a=np.array(cube,copy=True); yy,xx=np.indices(a.shape[1:])
    span=times[-1]-times[0]
    if span<=0 or sigma<=0: raise ValueError("bad baseline or sigma")
    for i,q in enumerate((times-times[0])/span):
        a[i]+=amplitude*np.exp(-((xx-x-q*dx)**2+(yy-y-q*dy)**2)/(2*sigma**2))
    return a

def run_injections(cube,times,out):
    span=float(times[-1]-times[0]); rng=np.random.default_rng(20261211)
    ny,nx=cube.shape[1:]; truth=[]
    for _ in range(8):
        x=int(rng.integers(14,nx-14)); y=int(rng.integers(14,ny-14))
        dx,dy=[(-4,2),(4,-2),(2,4),(-2,-4)][len(truth)%4]
        truth.append((x,y,dx,dy))
    base,_=scan(cube,times,6/span,2/span,threshold=5)
    def hit(hits,t):
        x,y,dx,dy=t
        return any(np.hypot(hx-x,hy-y)<=2 and np.hypot(hx+vx*span-x-dx,hy+vy*span-y-dy)<=3
                   for _,hx,hy,vx,vy in hits)
    results=[]
    for amp in [0,1,2,4,8]:
        matched=0
        for t in truth:
            hits=base if amp==0 else scan(inject(cube,times,t,amp),times,6/span,2/span,threshold=5)[0]
            matched+=int(hit(hits,t))
        lo,hi=wilson_interval(matched,len(truth))
        results.append({"peak_amplitude_normalized":amp,"matches":matched,"trials":len(truth),
            "fraction":matched/len(truth),"nominal_wilson95":[lo,hi]})
    report={"evidence":"INJECTION_ON_REGISTERED_REAL_BACKGROUND","seed":20261211,"truth_endpoints":truth,
        "results":results,"baseline_unreviewed_candidates":len(base),
        "warning":"Same field and positions reused; nominal binomial intervals ignore correlations. Injections are Gaussian in normalized reprojected images, not detector-level physical completeness. No archive masks or formal false alarm calibration."}
    (out/"injection_summary.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(7,4),layout="constrained")
    x=np.array([r["peak_amplitude_normalized"] for r in results]); y=np.array([r["fraction"] for r in results])
    lo=np.array([r["nominal_wilson95"][0] for r in results]); hi=np.array([r["nominal_wilson95"][1] for r in results])
    ax.errorbar(x,y,yerr=[np.maximum(0,y-lo),np.maximum(0,hi-y)],fmt="o-",capsize=4)
    ax.set(xlabel="Injected peak / robust frame noise",ylabel="Matched fraction",ylim=(-.04,1.04),title="Exploratory injections on one real registered field")
    fig.savefig(out/"injection_recovery.png",dpi=160); plt.close(fig)
    return report

def run(out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    query=query_url(255.57691,12.28378,2458630,2458660,"zr")
    data=read_bounded(query); (out/"archive_response.csv").write_bytes(data)
    rows,rejected=parse_metadata(data); windows=select_windows(rows)
    attempts=[]; chosen=None; cache={}
    for group in windows[:3]:
        frames=[]; wcs=[]; records=[]
        for r in group:
            url=r["difference_url"]+"?"+urlencode({"center":"255.57691,12.28378","size":"100arcsec","gzip":"false"})
            key=r["product_id"]
            if key not in cache:
                try:
                    raw=read_bounded(url,12_000_000)
                    a,w=read_cutout(raw)
                    fname=key+".fits"; (out/fname).write_bytes(raw)
                    rec={"product_id":key,"source_url":url,"sha256":hashlib.sha256(raw).hexdigest(),"mjd":r["mjd_mid"],"file":fname}
                    cache[key]=(a,w,rec); attempts.append({"product":key,"status":"OK"})
                except Exception as e:
                    cache[key]=None; attempts.append({"product":key,"status":"FAILED","error":str(e)[:500]})
            if cache[key] is not None:
                a,w,rec=cache[key]; frames.append(a); wcs.append(w); records.append(rec)
        if len(frames)==4:
            ref=wcs[0]; shape=frames[0].shape; aligned=[]
            for a,w in zip(frames,wcs):
                b,foot=reproject_interp((a,w),ref,shape_out=shape)
                b[foot<.99]=np.nan; aligned.append(b)
            a=np.asarray(aligned)
            if min(shape)>=48 and np.mean(np.isfinite(a).all(axis=0))>=.8:
                chosen=(a,ref,records); break
    (out/"download_attempts.json").write_text(json.dumps({"query":query,"metadata_sha256":hashlib.sha256(data).hexdigest(),
        "records":len(rows),"rejected":rejected,"windows":len(windows),"attempts":attempts},indent=2))
    if chosen is None:
        print("IMAGE_WINDOW_FAILURE "+json.dumps({"windows":len(windows),"attempts":attempts}))
        raise RuntimeError("No complete difference-image window; see download_attempts.json")
    a,w,records=chosen; times=np.array([r["mjd"] for r in records]); span=float(times[-1]-times[0])
    save_cube(out/"real_cube.npz",a,times,w.to_header(),records)
    hits=search(out/"real_cube.npz",out/"search",vmax=6/span,step=2/span,threshold=5,controls=3)
    report=run_injections(normalize(a),times,out)
    result={"evidence":"REAL_DIFFERENCE_IMAGE_EXPLORATORY","epochs":len(a),"baseline_days":span,
        "shape":list(a.shape),"common_finite_fraction":float(np.mean(np.isfinite(a).all(axis=0))),
        "unreviewed_candidates":len(hits),"injections":report["results"],
        "warning":"No known-object recovery, archive mask interpretation, orbit or confirmed discovery."}
    (out/"image_pilot_summary.json").write_text(json.dumps(result,indent=2,allow_nan=False))
    print("IMAGE_PILOT_RESULT "+json.dumps(result,allow_nan=False))
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--out",default="runs/real_images"); a=p.parse_args(); run(a.out)
