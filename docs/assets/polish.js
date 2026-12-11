'use strict';
/* Presentation-only animation. Measured scientific evidence is never animated as a live measurement. */
(()=>{
const $=id=>document.getElementById(id),reduced=matchMedia('(prefers-reduced-motion: reduce)');
const photo=$('hero-photo-image');if(photo){photo.addEventListener('error',()=>{photo.dataset.error='true';});if(photo.complete&&!photo.naturalWidth)photo.dataset.error='true';}
const nav=[...document.querySelectorAll('.nav a[href^="#"]')];if('IntersectionObserver'in window){const obs=new IntersectionObserver(entries=>{for(const e of entries)if(e.isIntersecting){nav.forEach(a=>a.classList.toggle('active',a.hash==='#'+e.target.id));}},{rootMargin:'-10% 0px -65% 0px'});for(const a of nav){const t=$(a.hash.slice(1));if(t)obs.observe(t);}}
function cycle(btn,interval,step){let timer=null;const b=$(btn);if(!b)return;const pause=()=>{if(timer!==null){clearInterval(timer);timer=null;}b.setAttribute('aria-pressed','false');b.textContent=b.dataset.play;};b.addEventListener('click',()=>{if(timer!==null){pause();return;}b.setAttribute('aria-pressed','true');b.textContent='Pause';step();timer=setInterval(step,interval);});document.addEventListener('visibilitychange',()=>{if(document.hidden)pause();});reduced.addEventListener?.('change',()=>{if(reduced.matches)pause();});}
if($('hero-epoch-0')){let epoch=0;const figs=[...document.querySelectorAll('.epoch-grid figure')];const step=()=>{figs.forEach((f,i)=>f.classList.toggle('active-epoch',i===epoch));$('hero-epoch-status').textContent='Exposure '+(epoch+1)+' of 4 · synthetic sequence';epoch=(epoch+1)%4;};step();cycle('hero-play',850,step);}
if($('surface-canvas')){cycle('surface-spin',75,()=>{const slider=$('surface-yaw');let v=Number(slider.value)+5;if(v>180)v=-180;slider.value=String(v);slider.dispatchEvent(new Event('input',{bubbles:true}));});}
})();
