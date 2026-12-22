// how the camera travels: t 0..1 over the whole move (42 pictures)
(()=>{const N=42,ss=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)},sm=x=>x*x*x*(10-15*x+6*x*x);
const V=.0345,T0=.62;                                            // the ride's own speed: his world grows by this much per picture; it sets off at T0
const left=t=>{let s=0;const n=60;for(let i=0;i<n;i++){const x=t+(1-t)*(i+.5)/n;s+=V*ss(T0,.97,x)}return s*(1-t)*N/n};
window.PATH={N,ease:t=>.62*sm(t)+.38*ss(0,1,t),raw:t=>1-ss(.0,.07,t),a:t=>ss(.02,.11,t),e:t=>ss(.86,.965,t),full:t=>ss(.93,1,t),run:t=>1500*ss(.48,.98,t),zoom:t=>Math.exp(left(t))}})();
