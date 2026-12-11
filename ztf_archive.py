"""Bounded public ZTF metadata discovery; no authentication or fabricated rows."""
import argparse,csv,hashlib,io,json,math,re
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from urllib.error import HTTPError, URLError
import time
from datetime import datetime,timezone
BASE="https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci"
DATA="https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci"
COLS=("filefracday","field","filtercode","ccdid","imgtypecode","qid","obsjd","exptime","infobits")
def query_url(ra,dec,jd0,jd1,band):
    if not all(map(math.isfinite,[ra,dec,jd0,jd1])) or not 0<=ra<360 or not -90<=dec<=90:
        raise ValueError("invalid coordinates or dates")
    if not 0<jd1-jd0<=60 or band not in ("zg","zr","zi"):
        raise ValueError("select one band and <=60 days")
    where=f"obsjd BETWEEN {jd0:.8f} AND {jd1:.8f} AND filtercode='{band}' AND infobits=0 AND imgtypecode='o'"
    return BASE+"?"+urlencode({"POS":f"{ra},{dec}","WHERE":where,"COLUMNS":",".join(COLS),"ct":"csv"})
def normalize(row):
    stamp=str(row["filefracday"]).strip()
    if not re.fullmatch(r"[0-9]{14}",stamp): raise ValueError("invalid filefracday")
    field=int(row["field"]); ccd=int(row["ccdid"]); q=int(row["qid"])
    band=row["filtercode"].strip(); typ=row["imgtypecode"].strip()
    if not 0<=field<=999999 or not 1<=ccd<=16 or q not in (1,2,3,4) or band not in ("zg","zr","zi") or typ!="o":
        raise ValueError("invalid product identity")
    exp=float(row["exptime"]); jd=float(row["obsjd"])
    if not math.isfinite(jd) or not math.isfinite(exp) or exp<=0 or int(row["infobits"])!=0:
        raise ValueError("invalid exposure or flags")
    prefix=f"{DATA}/{stamp[:4]}/{stamp[4:8]}/{stamp[8:]}/ztf_{stamp}_{field:06d}_{band}_c{ccd:02d}_{typ}_q{q}"
    return {"product_id":prefix.rsplit("/",1)[1],"mjd_mid":jd-2400000.5+exp/172800,
            "exptime_s":exp,"filter":band,"field":field,"ccdid":ccd,"qid":q,
            "difference_url":prefix+"_scimrefdiffimg.fits.fz","mask_url":prefix+"_mskimg.fits",
            "science_url":prefix+"_sciimg.fits"}
def read_bounded(url,max_bytes=5_000_000):
    for attempt in range(3):
        try:
            with urlopen(Request(url,headers={"User-Agent":"FaintTrackSurvey/0.1 research metadata"}),timeout=60) as r:
                data=r.read(max_bytes+1)
            break
        except (HTTPError, URLError, TimeoutError) as exc:
            if isinstance(exc, HTTPError) and exc.code not in (429, 500, 502, 503, 504):
                raise
            if attempt == 2:
                raise
            time.sleep(5 * 2**attempt)
    if len(data)>max_bytes: raise ValueError("metadata response exceeds limit")
    return data
def parse_metadata(data):
    reader=csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    if not reader.fieldnames or not set(COLS).issubset(reader.fieldnames):
        raise ValueError("unexpected archive response schema")
    records={}; rejected=0
    for row in reader:
        try:
            d=normalize(row); records[d["product_id"]]=d
        except (ValueError,TypeError,KeyError): rejected+=1
    return sorted(records.values(),key=lambda x:x["mjd_mid"]),rejected
def main():
    p=argparse.ArgumentParser(); p.add_argument("--ra",type=float,required=True); p.add_argument("--dec",type=float,required=True)
    p.add_argument("--jd-start",type=float,required=True); p.add_argument("--jd-end",type=float,required=True)
    p.add_argument("--band",choices=["zg","zr","zi"],default="zr"); p.add_argument("--out",type=Path,required=True)
    a=p.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
    url=query_url(a.ra,a.dec,a.jd_start,a.jd_end,a.band)
    data=read_bounded(url); (a.out/"archive_response.csv").write_bytes(data)
    rows,rejected=parse_metadata(data)
    fields=["product_id","mjd_mid","exptime_s","filter","field","ccdid","qid","difference_url","mask_url","science_url"]
    with (a.out/"products.csv").open("w",newline="") as h:
        w=csv.DictWriter(h,fieldnames=fields); w.writeheader(); w.writerows(rows)
    info={"evidence":"REAL_ARCHIVE_METADATA_ONLY","query":url,"retrieved_utc":datetime.now(timezone.utc).isoformat(),
          "sha256":hashlib.sha256(data).hexdigest(),"unique_products":len(rows),"rejected_rows":rejected,
          "baseline_days":rows[-1]["mjd_mid"]-rows[0]["mjd_mid"] if rows else None,
          "warning":"Difference file existence, access, WCS, masks and known-object recovery not verified."}
    (a.out/"metadata_summary.json").write_text(json.dumps(info,indent=2,allow_nan=False))
    print(json.dumps(info,allow_nan=False))
if __name__=="__main__": main()
