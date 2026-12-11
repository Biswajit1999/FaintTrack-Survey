"""Small synthetic completeness experiment; not a survey selection function."""
import csv
from pathlib import Path
import numpy as np
from fainttrack import synthetic,normalize,scan
def main():
    out=Path('runs/benchmark.csv'); out.parent.mkdir(exist_ok=True)
    with out.open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['amplitude','seed','recovered','peak','n_candidates'])
        for amplitude in (0,1,2,3,4,6):
            for seed in range(10):
                cube,t,_,truth=synthetic(seed,amplitude)
                hits,peak=scan(normalize(cube),t,3,1,5)
                recovered=any(np.hypot(x-truth['x'],y-truth['y'])<=2 and np.hypot(vx-truth['vx'],vy-truth['vy'])<=1 for _,x,y,vx,vy in hits)
                w.writerow([amplitude,seed,int(recovered) if amplitude else '',peak,len(hits)])
if __name__=='__main__': main()
