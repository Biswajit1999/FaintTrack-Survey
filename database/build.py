"""Reconstruct a versioned SQLite evidence database from original Actions ZIPs.
Python 3.10+, numpy. No raw files are silently downloaded or synthesized.
"""
import argparse,csv,hashlib,io,json,sqlite3,zipfile
from pathlib import Path
import numpy as np
RUNS={
'fainttrack':{16494578884:(48731585488,'archive_metadata','REAL_METADATA','2c6769a5db33b34666a3929dbb9c60194186bed80a72ef2d3a4e5a2551596587'),16496099924:(48734634014,'image_pilot','REAL_IMAGE_AND_INJECTION','3a443c4a44cc773d2cc261f6d99ad52df8166b6da8bc9d440e46f1709c31a8b7'),16496692513:(48734872215,'masci_control','REAL_TARGETED_NEGATIVE','300c62a8efd5c4f2007ab2528c876749fa449246aa2c4b12511a193e9e022f5e'),16496262600:(48733780624,'failed_window','FAILED_SELECTION','057655f361188491780dfd839c3bb2b2a055b822769a41e97c6b2cccdde20a2c')},
'photonsense':{16496355385:(48733786468,'terrain_holdout','REAL_LIDAR','aaa8aa0d3d28c6529e32678fb408c9591ae243c8aaa26bebb44d6fa78ddb8a89'),16495653126:(48734228246,'fusion','SYNTHETIC','9add9a4c87573c4d02a86bbe23b5b92159853a50be1639e201686e2f89d943eb'),16497792234:(48737380400,'terrain_replication','REAL_LIDAR','860f9a770f0482835eb326c734d7d7ba69abcbe38a7917877055381ca79b5643')},
}
SCHEMA='''
PRAGMA foreign_keys=ON;
CREATE TABLE experiment(run_id INTEGER PRIMARY KEY,name TEXT NOT NULL,evidence TEXT NOT NULL,artifact_id INTEGER UNIQUE NOT NULL,archive_sha256 TEXT NOT NULL,run_url TEXT NOT NULL);
CREATE TABLE source_file(run_id INTEGER REFERENCES experiment,path TEXT,sha256 TEXT NOT NULL,size_bytes INTEGER NOT NULL,PRIMARY KEY(run_id,path));
CREATE TABLE evidence_document(run_id INTEGER,path TEXT,content TEXT NOT NULL,PRIMARY KEY(run_id,path),FOREIGN KEY(run_id,path) REFERENCES source_file(run_id,path));
CREATE TABLE exposure(run_id INTEGER REFERENCES experiment,product_id TEXT,mjd_mid REAL,exposure_s REAL,band TEXT,field INTEGER,ccd INTEGER,quadrant INTEGER,difference_url TEXT,mask_url TEXT,science_url TEXT,PRIMARY KEY(run_id,product_id));
CREATE TABLE image_product(run_id INTEGER REFERENCES experiment,product_id TEXT,mjd REAL,url TEXT,sha256 TEXT,PRIMARY KEY(run_id,product_id));
CREATE TABLE candidate(run_id INTEGER REFERENCES experiment,candidate_id INTEGER,score REAL,x_px REAL,y_px REAL,vx_px_day REAL,vy_px_day REAL,ra_deg REAL,dec_deg REAL,mjd REAL,min_edge_px REAL,disposition TEXT,PRIMARY KEY(run_id,candidate_id));
CREATE TABLE injection(run_id INTEGER REFERENCES experiment,amplitude REAL,matches INTEGER CHECK(matches>=0),trials INTEGER CHECK(trials>=matches),fraction REAL CHECK(fraction BETWEEN 0 AND 1),nominal_ci_low REAL,nominal_ci_high REAL,PRIMARY KEY(run_id,amplitude));
CREATE TABLE injection_track(run_id INTEGER REFERENCES experiment,track_id INTEGER,x0 REAL,y0 REAL,dx REAL,dy REAL,PRIMARY KEY(run_id,track_id));
CREATE TABLE known_epoch(run_id INTEGER REFERENCES experiment,product_id TEXT,object_name TEXT,epoch_mjd_reported REAL,ra_pred_deg REAL,dec_pred_deg REAL,target_score REAL,offset_px REAL,peak_ra_deg REAL,peak_dec_deg REAL,passes_gate INTEGER,status TEXT,sha256 TEXT,source_url TEXT,PRIMARY KEY(run_id,product_id));
CREATE TABLE offset_control(run_id INTEGER,product_id TEXT,control_index INTEGER,score REAL,PRIMARY KEY(run_id,product_id,control_index),FOREIGN KEY(run_id,product_id) REFERENCES known_epoch(run_id,product_id));
CREATE TABLE terrain_patch(run_id INTEGER REFERENCES experiment,patch TEXT,n_points INTEGER,n_ground INTEGER,min_x REAL,min_y REAL,max_x REAL,max_y REAL,horizontal_unit TEXT,vertical_unit TEXT,x_to_m REAL,y_to_m REAL,z_to_m REAL,crs_wkt TEXT,source_url TEXT,point_sha256 TEXT,PRIMARY KEY(run_id,patch));
CREATE TABLE lidar_point(run_id INTEGER,patch TEXT,point_index INTEGER,x_native REAL,y_native REAL,z_native REAL,classification INTEGER,PRIMARY KEY(run_id,patch,point_index),FOREIGN KEY(run_id,patch) REFERENCES terrain_patch(run_id,patch));
CREATE TABLE terrain_metric(run_id INTEGER,patch TEXT,fold TEXT,model TEXT,n INTEGER,bias_m REAL,rmse_m REAL,mae_m REAL,p95_abs_m REAL,PRIMARY KEY(run_id,patch,fold,model),FOREIGN KEY(run_id,patch) REFERENCES terrain_patch(run_id,patch));
CREATE TABLE fusion_metric(run_id INTEGER REFERENCES experiment,scene_seed INTEGER,model TEXT,rmse REAL,PRIMARY KEY(run_id,scene_seed,model));
CREATE TABLE knowledge_document(path TEXT PRIMARY KEY,sha256 TEXT NOT NULL,content TEXT NOT NULL);
CREATE INDEX exposure_time ON exposure(mjd_mid);
CREATE INDEX point_class ON lidar_point(run_id,patch,classification);
CREATE VIEW ground_points AS SELECT * FROM lidar_point WHERE classification=2;
CREATE VIEW terrain_summary AS SELECT * FROM terrain_metric WHERE fold='pooled';
CREATE VIEW injection_summary AS SELECT amplitude,matches,trials,fraction,nominal_ci_low,nominal_ci_high FROM injection;
'''
def sha(data): return hashlib.sha256(data).hexdigest()
def rows(z,p): return list(csv.DictReader(io.StringIO(z.read(p).decode('utf-8-sig'))))
def obj(z,p): return json.loads(z.read(p))
def put(db,table,values): db.execute('INSERT INTO '+table+' VALUES ('+','.join('?' for _ in values)+')',values)
def build(project,artifacts,out,repo=None):
    out=Path(out);artifacts=Path(artifacts)
    if out.exists(): raise FileExistsError(out)
    # Validate all source archives before creating any output database.
    for aid,(_,_,_,digest) in RUNS[project].items():
        path=artifacts/f'github-actions-artifact-{aid}.zip'
        if sha(path.read_bytes())!=digest: raise ValueError(f'archive checksum mismatch: {aid}')
    out.parent.mkdir(parents=True,exist_ok=True)
    owner_repo='FaintTrack-Survey' if project=='fainttrack' else 'PhotonSense-Lab'
    with sqlite3.connect(out) as db:
        db.executescript(SCHEMA)
        for aid,(rid,name,kind,digest) in RUNS[project].items():
            raw=(artifacts/f'github-actions-artifact-{aid}.zip').read_bytes()
            if sha(raw)!=digest: raise ValueError('archive changed')
            put(db,'experiment',(rid,name,kind,aid,digest,f'https://github.com/Biswajit1999/{owner_repo}/actions/runs/{rid}'))
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                for p in z.namelist():
                    if p.endswith('/'):continue
                    data=z.read(p);put(db,'source_file',(rid,p,sha(data),len(data)))
                    if p.endswith(('.json','.csv','.tbl')):put(db,'evidence_document',(rid,p,data.decode('utf-8-sig')))
                if name=='archive_metadata':
                    for r in rows(z,'products.csv'):
                        put(db,'exposure',(rid,r['product_id'],float(r['mjd_mid']),float(r['exptime_s']),r['filter'],int(r['field']),int(r['ccdid']),int(r['qid']),r['difference_url'],r['mask_url'],r['science_url']))
                if name=='image_pilot':
                    d=obj(z,'search/summary.json');inj=obj(z,'injection_summary.json')
                    with np.load(io.BytesIO(z.read('real_cube.npz')),allow_pickle=False) as cube:
                        times=cube['times'];ny,nx=cube['cube'].shape[1:];dt=times-times[0]
                    for r in d['provenance']:put(db,'image_product',(rid,r['product_id'],r['mjd'],r['source_url'],r['sha256']))
                    for r in rows(z,'search/candidates.csv'):
                        x,y,vx,vy=[float(r[k]) for k in ['x','y','vx_pix_day','vy_pix_day']];xx=x+vx*dt;yy=y+vy*dt
                        edge=float(np.min([xx,yy,nx-1-xx,ny-1-yy]))
                        put(db,'candidate',(rid,int(r['id']),float(r['score']),x,y,vx,vy,float(r['ra_deg']),float(r['dec_deg']),float(r['mjd']),edge,'REJECT_EDGE_GATE' if edge<10 else 'REQUIRES_REVIEW'))
                    for r in inj['results']:put(db,'injection',(rid,r['peak_amplitude_normalized'],r['matches'],r['trials'],r['fraction'],*r['nominal_wilson95']))
                    for i,r in enumerate(inj['truth_endpoints']):put(db,'injection_track',(rid,i,*r))
                if name=='masci_control':
                    d=obj(z,'known_object.json')
                    for r in d['epochs']:
                        c=r.get('control_scores',[]);score=r.get('target_score');passes=int(score is not None and bool(c) and score>=5 and score>max(c))
                        put(db,'known_epoch',(rid,r['id'],d['object'],r['epoch_mjd_reported'],r['ra_pred_deg'],r['dec_pred_deg'],score,r.get('offset_px'),r.get('peak_ra_deg'),r.get('peak_dec_deg'),passes,r['status'],r.get('sha256'),r['url']))
                        for i,v in enumerate(c):put(db,'offset_control',(rid,r['id'],i,v))
                if name in ('terrain_holdout','terrain_replication'):
                    patches=[('central','acquisition/','validation.json')] if name=='terrain_holdout' else [(p,p+'/',p+'/validation.json') for p in ('west','east','south','north')]
                    for patch,prefix,validation in patches:
                        m=obj(z,prefix+'metrics.json');v=obj(z,validation);data=z.read(prefix+'points.npz')
                        if sha(data)!=m['points_sha256']:raise ValueError('point checksum mismatch')
                        with np.load(io.BytesIO(data),allow_pickle=False) as points:
                            xyz=points['xyz'];cls=points['classification']
                            if len(xyz)!=m['n_points'] or int((cls==2).sum())!=m['ground_points']:raise ValueError('point count mismatch')
                            axes=m['axes'];put(db,'terrain_patch',(rid,patch,len(xyz),m['ground_points'],*m['bounds_native'],axes[0]['unit'],axes[2]['unit'],*[a['unit_conversion'] for a in axes],m['crs_wkt'],m['source'],m['points_sha256']))
                            db.executemany('INSERT INTO lidar_point VALUES (?,?,?,?,?,?,?)',((rid,patch,i,*map(float,p),int(c)) for i,(p,c) in enumerate(zip(xyz,cls))))
                        def metric(fold,model,r):put(db,'terrain_metric',(rid,patch,fold,model,r['n'],r['bias_m'],r['rmse_m'],r['mae_m'],r['p95_abs_m']))
                        for k,r in v['models'].items():metric('pooled',k,r)
                        for f in v['folds']:
                            for k,r in f['models'].items():metric(','.join(map(str,f['block'])),k,r)
                if name=='fusion':
                    d=obj(z,'fusion_results.json')
                    for r in d['per_scene']:
                        for k in ('arithmetic','inverse_variance','psf_aware'):put(db,'fusion_metric',(rid,r['seed'],k,r[k]))
        if repo:
            root=Path(repo)
            docs=[root/'README.md',*sorted((root/'docs').rglob('*.md')),*sorted((root/'manuscript').rglob('*.md')),*sorted((root/'results').glob('*.json')),*sorted((root/'results').glob('*.csv'))]
            for p in docs:
                if p.is_file():
                    data=p.read_bytes();put(db,'knowledge_document',(str(p.relative_to(root)),sha(data),data.decode('utf-8')))
        if db.execute('PRAGMA integrity_check').fetchone()!=('ok',) or db.execute('PRAGMA foreign_key_check').fetchall():raise ValueError('integrity check failed')
        counts={t:db.execute('SELECT count(*) FROM '+t).fetchone()[0] for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")}
    print(json.dumps({'project':project,'tables':counts,'integrity':'ok'},indent=2));return counts
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('project',choices=RUNS);p.add_argument('--artifacts',required=True);p.add_argument('--out',required=True);p.add_argument('--repo');a=p.parse_args();build(a.project,a.artifacts,a.out,a.repo)
