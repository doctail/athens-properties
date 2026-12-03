window.FA=(()=>{
// Timeline a keyframe con curve di easing. Ogni chiave: [t, valore, easing verso la chiave successiva]
const EZ={lin:[0,0,1,1],io:[.42,0,.58,1],out:[.12,.75,.25,1],in:[.55,0,.9,.45],bk:[.25,1.7,.5,1],snap:[.05,.9,.2,1]};
function bez(p,x){const [a,b,c,d]=p;let lo=0,hi=1,t=x;for(let i=0;i<24;i++){t=(lo+hi)/2;const X=3*(1-t)*(1-t)*t*a+3*(1-t)*t*t*c+t*t*t;if(X<x)lo=t;else hi=t}
 return 3*(1-t)*(1-t)*t*b+3*(1-t)*t*t*d+t*t*t}
function track(keys,t){if(t<=keys[0][0])return keys[0][1];for(let i=0;i<keys.length-1;i++){const [t0,v0,e]=keys[i],[t1,v1]=keys[i+1];if(t<=t1){if(e==='hold')return v0;const k=(t-t0)/(t1-t0);return v0+(v1-v0)*bez(EZ[e||'io'],k)}}return keys[keys.length-1][1]}
function step(keys,t){let v=keys[0][1];for(const [tt,vv] of keys){if(t>=tt)v=vv}return v}

return {track,step,EZ,bez};})();
