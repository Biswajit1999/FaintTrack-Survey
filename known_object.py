"""Targeted known-asteroid recovery diagnostic, not blind discovery.

IRSA MOST returns predicted positions and image identifiers. Evaluate a fixed
local score around each prediction and matched offset controls. This is not
formal astrometry/photometry or an independent orbit determination.
"""
import argparse,csv,hashlib,json,re
from pathlib import Path
from urllib.parse import urlencode
import numpy as np
from astropy.table import Table
from scipy.ndimage import gaussian_filter
from ztf_archive import DATA,read_bounded
from real_image_pilot import read_cutout
MOST="https://irsa.ipac.caltech.edu/cgi-bin/MOST/nph-most"
OFFSETS=((12,0),(-12,0),(0,12),(0,-12),(9,9),(-9,9),(9,-9),(-9,-9))
def product(row):
    stamp=str(row["filefracday"]).strip()
    if not re.fullmatch(r"[0-9]{14}",stamp): raise ValueError("bad file stamp")
    field=int(row["field"]); ccd=int(row["ccdid"]); q=int(row["qid"])
    band=str(row["filtercode"]).strip(); typ=str(row["imgtypecode"]).strip()
    if not 0<=field<=999999 or not 1<=ccd<=16 or q not in (1,2,3,4) or band not in ("zg","zr","zi") or typ!="o":
        raise ValueError("bad product identity")
    stem=f"ztf_{stamp}_{field:06d}_{band}_c{ccd:02d}_{typ}_q{q}"
    return stem,f"{DATA}/{stamp[:4]}/{stamp[4:8]}/{stamp[8:]}/{stem}_scimrefdiffimg.fits.fz"
def score_image(a,x,y):
    a=np.asarray(a,float)
    if a.ndim!=2 or not np.isfinite([x,y]).all(): raise ValueError("invalid image/position")
    good=np.isfinite(a); yy,xx=np.indices(a.shape)
    if good.mean()<.9: raise ValueError("insufficient finite pixels")
    m=np.median(a[good]); smooth=gaussian_filter(np.where(good,a-m,0),1.2)
    support=gaussian_filter(good.astype(float),1.2)>.999
    border=(xx>=5)&(yy>=5)&(xx<a.shape[1]-5)&(yy<a.shape[0]-5)
    bg=smooth[support&border&((xx-x)**2+(yy-y)**2>25)]
    if len(bg)<100: raise ValueError("insufficient background")
    med=np.median(bg); sig=1.4826*np.median(np.abs(bg-med))
    if sig<=0: raise ValueError("zero background scale")
    s=np.where(support&border,(smooth-med)/sig,np.nan)
    def peak(cx,cy):
        ok=np.isfinite(s)&((xx-cx)**2+(yy-cy)**2<=2**2)
        if not np.any(ok): return None
        iy,ix=np.unravel_index(np.argmax(np.where(ok,s,-np.inf)),s.shape)
        return {"score":float(s[iy,ix]),"x":int(ix),"y":int(iy),"offset_px":float(np.hypot(ix-cx,iy-cy))}
    t=peak(x,y); controls=[peak(x+dx,y+dy) for dx,dy in OFFSETS]
    if t is None or any(k is None for k in controls): raise ValueError("target or control lacks support")
    return t,controls,s
def run(out, object_name="Masci", start="2018 03 17", end="2018 12 31", vmag_range=None):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    query=MOST+"?"+urlencode({"catalog":"ztf","input_type":"name_input","obj_name":object_name,
        "obs_begin":start,"obs_end":end,"output_mode":"Brief"})
    raw=read_bounded(query,5_000_000); table_path=out/"most.tbl"; table_path.write_bytes(raw)
    table=Table.read(table_path,format="ascii.ipac")
    names={c.lower():c for c in table.colnames}
    identity=("filefracday","field","ccdid","qid","filtercode","imgtypecode")
    if not set(identity)<=set(names): raise ValueError("MOST product schema mismatch: "+",".join(table.colnames))
    if {"mjd_obs","ra_obs","dec_obs"}<=set(names):
        epoch,ra_key,dec_key,offset="mjd_obs","ra_obs","dec_obs",0
    elif {"obsjd","ra_obj","dec_obj"}<=set(names):
        epoch,ra_key,dec_key,offset="obsjd","ra_obj","dec_obj",2400000.5
    else: raise ValueError("MOST coordinate schema mismatch: "+",".join(table.colnames))
    if vmag_range is not None and "vmag" not in names:
        raise ValueError("Magnitude-filtered run requires MOST vmag column")
    eligible=[]
    for row in table:
        try:
            r={k:row[names[k]] for k in identity}
            pid,url=product(r)
            ra,dec,t=map(float,[row[names[ra_key]],row[names[dec_key]],row[names[epoch]]])
            t-=offset
            mag=float(row[names["vmag"]]) if "vmag" in names else None
            if mag is not None and not np.isfinite(mag): mag=None
            if vmag_range is not None and (mag is None or not vmag_range[0]<=mag<=vmag_range[1]): continue
            if np.isfinite([ra,dec,t]).all() and 0<=ra<360 and -90<=dec<=90:
                eligible.append((t,pid,url,ra,dec,mag))
        except (ValueError,TypeError,KeyError): continue
    eligible.sort(); seen=set(); selected=[]
    for t,pid,url,ra,dec,mag in eligible:
        # One exposure per UTC day; deterministic before examining any pixels.
        day=int(np.floor(t))
        if day in seen: continue
        seen.add(day); selected.append((t,pid,url,ra,dec,mag))
        if len(selected)==8: break
    results=[]; panels=[]
    for t,pid,url,ra,dec,mag in selected:
        cut=url+"?"+urlencode({"center":f"{ra:.8f},{dec:.8f}","size":"70arcsec","gzip":"false"})
        rec={"epoch_mjd_reported":t,"id":pid,"ra_pred_deg":ra,"dec_pred_deg":dec,"predicted_vmag":mag,"url":cut}
        try:
            buf=read_bounded(cut,12_000_000); (out/(pid+".fits")).write_bytes(buf)
            a,w=read_cutout(buf); x,y=w.world_to_pixel_values(ra,dec)
            target,controls,s=score_image(a,float(x),float(y))
            peak_ra,peak_dec=w.pixel_to_world_values(target["x"],target["y"])
            rec.update(status="SCORED",sha256=hashlib.sha256(buf).hexdigest(),
                target_score=target["score"],offset_px=target["offset_px"],
                peak_ra_deg=float(peak_ra),peak_dec_deg=float(peak_dec),
                control_scores=[c["score"] for c in controls])
            panels.append((s,float(x),float(y),target,t))
        except Exception as e: rec.update(status="FAILED",error=str(e)[:500])
        results.append(rec)
    scored=[r for r in results if r["status"]=="SCORED"]
    count=sum(r["target_score"]>=5 and r["target_score"]>max(r["control_scores"]) for r in scored)
    report={"evidence":"TARGETED_KNOWN_OBJECT_EXPLORATORY","object":object_name,"predicted_vmag_range":vmag_range,"query":query,
        "metadata_sha256":hashlib.sha256(raw).hexdigest(),"metadata_rows":len(table),"coordinate_columns":[ra_key,dec_key],"epoch_column":epoch,
        "selected_nights":len(selected),"scored_nights":len(scored),"target_exceeds_5_and_all_controls":count,
        "epochs":results,"warning":"IRSA predicted positions used to select images; no independent orbit solution. Reported epoch is not independently verified as mid-exposure; no precision astrometry. Scores are robust rankings, not sigma probabilities; difference masks and flux calibration not incorporated. A positive diagnostic needs visual review."}
    (out/"known_object.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    print("KNOWN_OBJECT_RESULT "+json.dumps({k:v for k,v in report.items() if k!="epochs"},allow_nan=False))
    if panels:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig,ax=plt.subplots(2,4,figsize=(12,6),layout="constrained")
        for p in ax.flat: p.axis("off")
        for p,(s,x,y,t,mjd) in zip(ax.flat,panels):
            p.imshow(s,origin="lower",cmap="gray",vmin=-3,vmax=7)
            p.plot(x,y,"c+",ms=10); p.plot(t["x"],t["y"],"ro",mfc="none",ms=6)
            p.set_title(f"MJD {mjd:.3f}, score {t['score']:.2f}",fontsize=8)
        fig.suptitle("Known asteroid: predicted position (+) and local peak (circle)")
        fig.savefig(out/"known_object.png",dpi=160); plt.close(fig)
    if len(scored)<3: raise RuntimeError("Fewer than three scoreable nights; inspect known_object.json")
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--out",default="runs/known_object")
    p.add_argument("--object",default="Masci");p.add_argument("--start",default="2018 03 17");p.add_argument("--end",default="2018 12 31");p.add_argument("--vmag",nargs=2,type=float)
    a=p.parse_args(); run(a.out,a.object,a.start,a.end,a.vmag)
