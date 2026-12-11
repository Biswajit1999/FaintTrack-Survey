"""FT-05: morphology and predicted-coordinate audit of frozen FT-04 tracks."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from temporal_holdout import load,robust

def morphology(image,x,y):
    yy,xx=np.indices(image.shape,dtype=float);u=xx-x;v=yy-y
    ok=(u*u+v*v<=36)&np.isfinite(image)
    if ok.sum()<90:return {'status':'INSUFFICIENT_SUPPORT','n':int(ok.sum())}
    u,v,z=u[ok],v[ok],robust(image)[ok]
    g=np.exp(-(u*u+v*v)/(2*1.2**2))
    b=np.column_stack((np.ones(len(u)),u,v))
    models=[b,np.column_stack((b,g)),np.column_stack((b,g,u*g,v*g))]
    coef=[np.linalg.lstsq(a,z,rcond=None)[0] for a in models]
    rss=[float(np.sum((z-a@c)**2)) for a,c in zip(models,coef)]
    bg=b@coef[0];res=z-bg
    return {'status':'OK','n':len(z),'psf_amplitude':float(coef[1][3]),
            'psf_fractional_rss_reduction':float(1-rss[1]/max(rss[0],1e-30)),
            'dipole_extra_fractional_rss_reduction':float(1-rss[2]/max(rss[1],1e-30)),
            'dipole_to_psf_ratio':float(np.hypot(*coef[2][4:6])/max(abs(coef[2][3]),1e-12)),
            'negative_to_positive_residual_ratio':float(np.sum(np.maximum(-res,0))/max(np.sum(np.maximum(res,0)),1e-12)),
            'rss':rss}
def audit(d,a,t,track):
    w=WCS(fits.Header.fromstring(d['wcs_header'],sep='')).celestial
    q=(t-t[0])/(t[-1]-t[0]);rows=[]
    for i,frac in enumerate(q):
        x=track['x']+frac*track['dx_total_px'];y=track['y']+frac*track['dy_total_px']
        ra,dec=w.pixel_to_world_values(x,y)
        xx,yy=w.world_to_pixel_values(ra,dec)
        assert np.hypot(xx-x,yy-y)<1e-4
        rows.append({'epoch':i,'mjd_utc':float(t[i]),'predicted_x':float(x),'predicted_y':float(y),'predicted_ra_deg':float(ra),'predicted_dec_deg':float(dec),'diagnostic':morphology(a[i],x,y)})
    return rows
def main(root,previous,out):
    manifest=json.loads((root/'manifest.json').read_text());source=previous.read_bytes()
    prior=json.loads(source);results=[]
    for rec in manifest['datasets']:
        d,a,t=load(root/rec['path'],rec)
        old=next(r for r in prior['fields'] if r['dataset']==rec['key'])
        assert old['source_sha256']==rec['sha256']
        tracks=[]
        for domain in old['domains']:
            if domain['status']!='OK':continue
            for name,track in domain['tracks'].items():
                rows=audit(d,a,t,track)
                tracks.append({'domain':domain['domain'],'template':name,'track':track,'epochs':rows,
                    'disposition':'REVIEW_ONLY_NOT_CONFIRMED'})
        results.append({'dataset':rec['key'],'source_sha256':rec['sha256'],'tracks':tracks})
    report={'evidence':'REAL_RETROSPECTIVE_MORPHOLOGY_AUDIT','ft04_sha256':hashlib.sha256(source).hexdigest(),'fields':results,'warning':'Predicted WCS positions are not measured centroids or independent astrometry. Fixed PSF width; derivative terms are a dipole proxy, not proof of artifact. RSS reduction is descriptive, not significance; noise correlated and native masks/variance absent. No ephemeris crossmatch or independent confirmation.'}
    out.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print('RESEARCH_RESULT '+json.dumps(report,separators=(',',':'),allow_nan=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('docs/data'));p.add_argument('--previous',type=Path,default=Path('results/ft04_summary.json'));p.add_argument('--out',type=Path,required=True);a=p.parse_args();main(a.data,a.previous,a.out)
