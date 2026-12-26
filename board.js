// Replay control for boards already drawn in the page. Stones are <g data-n>; without this script the final position stays visible.
for(const v of document.querySelectorAll('.v[data-total]')){
  const st=[...v.querySelectorAll('[data-n]')],T=+v.dataset.total,r=v.querySelector('input'),o=v.querySelector('output'),mk=v.querySelector('.mk');let n=T,t=0;
  const show=k=>{n=Math.max(0,Math.min(T,k));for(const s of st)s.style.display=+s.dataset.n<=n?'':'none';const l=st[n-1];
    if(mk){mk.style.display=l?'':'none';if(l){mk.setAttribute('cx',l.dataset.x);mk.setAttribute('cy',l.dataset.y)}}r.value=n;o.textContent=n+' / '+T};
  const stop=()=>{clearInterval(t);t=0;p.textContent='\u25B6';p.setAttribute('aria-label',p.dataset.play)};
  const [a,b,p,d]=v.querySelectorAll('button');
  a.onclick=()=>{stop();show(0)};b.onclick=()=>{stop();show(n-1)};d.onclick=()=>{stop();show(n+1)};
  p.onclick=()=>{if(t)return stop();if(n===T)show(+v.dataset.open);p.textContent='\u275A\u275A';p.setAttribute('aria-label',p.dataset.pause);t=setInterval(()=>{show(n+1);if(n===T)stop()},700)};
  r.oninput=()=>{stop();show(+r.value)};v.querySelector('.vc').hidden=false;show(T);
}
// Engine filter on the game list.
{const f=document.getElementById('ef');if(f)f.onchange=()=>{for(const r of document.querySelectorAll('.gt tbody tr'))r.hidden=!!f.value&&!r.dataset.e.split(' ').includes(f.value)}}
