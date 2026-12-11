"""Audit candidate tracks from a previously generated real-image run."""
import argparse,csv,json,hashlib
from pathlib import Path
import numpy as np

def edge_distance(x,y,vx,vy,times,shape):
    t=np.asarray(times,float)
    if t.ndim!=1 or len(t)<2 or not np.isfinite(t).all() or np.any(np.diff(t)<=0):
        raise ValueError("invalid epoch times")
    if len(shape)!=2 or min(shape)<2 or not np.isfinite([x,y,vx,vy]).all():
        raise ValueError("invalid geometry")
    x=x+vx*(t-t[0]); y=y+vy*(t-t[0])
    ny,nx=shape
    return float(np.min([x,y,nx-1-x,ny-1-y]))

def run(root,out,margin=10):
    root=Path(root); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    if margin<0 or not np.isfinite(margin): raise ValueError("invalid margin")
    cube_path=root/"real_cube.npz"
    summary=json.loads((root/"search/summary.json").read_text())
    digest=hashlib.sha256(cube_path.read_bytes()).hexdigest()
    if digest!=summary["input_sha256"]: raise ValueError("cube hash mismatch")
    with np.load(cube_path,allow_pickle=False) as d: cube=d["cube"]; times=d["times"]
    with (root/"search/candidates.csv").open() as f: rows=list(csv.DictReader(f))
    records=[]
    for r in rows:
        edge=edge_distance(*[float(r[k]) for k in ("x","y","vx_pix_day","vy_pix_day")],times,cube.shape[1:])
        records.append({**r,"min_edge_distance_px":edge,
            "review_status":"REJECT_EDGE_GATE" if edge<margin else "REQUIRES_INDEPENDENT_REVIEW"})
    null=[v for v in summary["permutation_maxima"] if v is not None]
    report={"input_sha256":digest,"margin_px":margin,"n_candidates":len(records),
        "n_rejected_edge":sum(r["review_status"]=="REJECT_EDGE_GATE" for r in records),
        "real_peak":summary["peak"],"permutation_maxima":null,
        "permutation_exceedances":sum(v>=summary["peak"] for v in null) if summary["peak"] is not None else None,
        "records":records,"warning":"Retrospective gate; not calibrated false-positive probability. No crossmatch or object confirmation."}
    (out/"audit.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    print("CANDIDATE_AUDIT_RESULT "+json.dumps(report,allow_nan=False))
    return report
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("root"); p.add_argument("--out",required=True); p.add_argument("--margin",type=float,default=10)
    a=p.parse_args(); run(a.root,a.out,a.margin)
