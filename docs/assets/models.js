function rng(seed){let s=seed>>>0;return ()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return (s+.5)/4294967296;};}

function normal(r){return Math.sqrt(-2*Math.log(r()))*Math.cos(2*Math.PI*r());}

function motionFrames(n,size,amp,v,noise,seed){const r=rng(seed);return Array.from({length:n},(_,i)=>Float64Array.from({length:size*size},(_,j)=>{const x=j%size,y=Math.floor(j/size),cx=size*.35+v*i,cy=size*.5;return noise*normal(r)+amp*Math.exp(-((x-cx)**2+(y-cy)**2)/(2*1.3**2));}));}

function stackFrames(frames,size,velocity){const a=new Float64Array(size*size);for(let y=0;y<size;y++)for(let x=0;x<size;x++){let sum=0,n=0;for(let i=0;i<frames.length;i++){const q=x+velocity*i,k=Math.floor(q),d=q-k;if(k>=0&&k+1<size){sum+=(1-d)*frames[i][y*size+k]+d*frames[i][y*size+k+1];n++;}}a[y*size+x]=n===frames.length?sum/n:NaN;}return a;}

function peakMetric(a,size){const cx=Math.round(size*.35),cy=Math.round(size*.5),bg=[];for(let y=5;y<size-5;y++)for(let x=5;x<size-5;x++)if(Math.hypot(x-cx,y-cy)>10&&Number.isFinite(a[y*size+x]))bg.push(a[y*size+x]);if(bg.length<2)return NaN;let mean=bg.reduce((s,v)=>s+v,0)/bg.length,sd=Math.sqrt(bg.reduce((s,v)=>s+(v-mean)**2,0)/(bg.length-1));return sd>0?(a[cy*size+cx]-mean)/sd:NaN;}

function orbit(a,e,phase){const M=phase*2*Math.PI;let E=M;for(let i=0;i<24;i++)E-=(E-e*Math.sin(E)-M)/(1-e*Math.cos(E));const x=a*(Math.cos(E)-e),y=a*Math.sqrt(1-e*e)*Math.sin(E);return {x,y,r:Math.hypot(x,y),period:Math.pow(a,1.5),residual:E-e*Math.sin(E)-M};}

function diffractionMTF(nu){return nu<=0?1:nu>=1?0:2/Math.PI*(Math.acos(nu)-nu*Math.sqrt(1-nu*nu));}

function optics(lambdaNm,fnumber,pitchUm){const l=lambdaNm*.001,cutoff=1/(l*fnumber),nyquist=1/(2*pitchUm);return {airyUm:2.44*l*fnumber,airyPx:2.44*l*fnumber/pitchUm,cutoff,nyquist,mtfNyquist:diffractionMTF(nyquist/cutoff)};}

function lidar(range,jitterPs){return {delayNs:2*range/299792458*1e9,sigmaMm:299792458*jitterPs*1e-12/2*1000};}

function terrain(seed,n,gap,rough){const r=rng(seed),truth=x=>.9*Math.sin(x*.14)+rough*Math.sin(x*.43)+.025*x;let train=[],test=[];for(let i=0;i<n;i++){let x=i*100/(n-1),z=truth(x)+.05*normal(r);if(Math.abs(x-50)>gap/2)train.push([x,z]);}for(let i=0;i<=100;i++){let x=i;if(Math.abs(x-50)<=gap/2)test.push([x,truth(x)]);}return {train,test,truth:Array.from({length:101},(_,i)=>[i,truth(i)])};}

function terrainPredict(train,x,mode,k=16){const p=[...train].sort((a,b)=>Math.abs(a[0]-x)-Math.abs(b[0]-x)).slice(0,k);let sw=0,sx=0,sy=0,sxx=0,sxy=0;for(const [u,z] of p){const d=u-x,w=1/Math.max(Math.abs(d),.2)**2;sw+=w;sx+=w*d;sy+=w*z;sxx+=w*d*d;sxy+=w*d*z;}if(mode==='idw')return sy/sw;const d=sw*sxx-sx*sx;return d>1e-12?(sy*sxx-sx*sxy)/d:sy/sw;}

function rmse(pred,truth){return Math.sqrt(pred.reduce((s,v,i)=>s+(v-truth[i])**2,0)/pred.length);}
const LabModels={rng,normal,motionFrames,stackFrames,peakMetric,orbit,diffractionMTF,optics,lidar,terrain,terrainPredict,rmse};
if(typeof module!=='undefined')module.exports=LabModels;
else globalThis.LabModels=LabModels;
