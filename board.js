// Replay boards, estimate panel, page language and the game filter. Everything is already drawn in the page; without this script it stays readable.
const $$=(s,r=document)=>[...r.querySelectorAll(s)],fill=(s,n,x)=>s.replace('{n}',n).replace('{x}',x);
const keep=(k,v)=>{try{return v===undefined?localStorage.getItem(k):localStorage.setItem(k,v)}catch{return null}};

// The estimate panel: split bar, verdict and cursor for one move. e is Black's share after each move, or null; win is 1 for Black, 2 for White.
function outlook(v,T){return v>=45&&v<=55?T.even:fill(T.ahd,'',v>50?T.black:T.white)}
function estimate(w,e,total,n,T,win,clip,opening=0){
 const q=s=>w.querySelector(s),fixed=n<=opening,end=n===total,
 v=!fixed&&n?e[n-1]:null,has=v!=null&&!fixed,bar=has?(v>=45&&v<=55?50:v>50?85:15):50;
 q('.pb').textContent='';q('.pw').textContent='';
 q('.wb i').style.width=bar+'%';q('.wb').hidden=fixed||!has||end;
 q('.vd').textContent=fixed?T.fo:end?(win?fill(T.won,'',win===1?T.black:T.white):T.draw):has?outlook(v,T):T.na;
 for(const el of w.querySelectorAll('.tnp,.tn'))el.hidden=!end;
 const at=n/total*100+'%';q('.cu').style.left=at;q('.cu').style.setProperty('--y',100-(has?Math.max(5,Math.min(95,v)):50)+'%');
 q('.cu').hidden=!has;q('.veil').style.left=at;
 const op=q('.op0');if(op){op.style.width=(opening/total*100)+'%';op.title=T.fo;op.setAttribute('aria-label',T.fo)}
 if(clip){const a=[];for(let k=opening+1;k<=n;k++)if(e[k-1]!=null)a.push([k/total*100,100-Math.max(5,Math.min(95,e[k-1]))]);
 q('.ar').setAttribute('d',a.length?'M'+a[0][0]+' 100L'+a.map(x=>x.join(' ')).join('L')+'L'+a.at(-1)[0]+' 100Z':'')}
}
// Page words for a replay page: the page is in English, the reader's last chosen language is applied on top.
let W={black:'Black',white:'White',even:'Even',ahd:'{x} is ahead',wng:'{x} is close to winning',won:'{x} won',fo:'Fixed opening · no assessment',na:'Assessment unavailable',draw:'Draw',play:'Play',pause:'Pause'},redraw=()=>{};
const here=document.documentElement.lang,gp=document.querySelector('.gp');
if(!gp&&document.querySelector('.lang'))keep('lang',here);
if(gp){
  const say=async l=>{
    const links=$$('.lang a');if(!links.some(a=>a.lang===l))return;
    if(l!=='en'||document.documentElement.lang!=='en'){
      let D;if(l==='en'){location.reload();return}
      try{D=(await(await fetch('/ui.json')).json())[l]}catch{return}
      W=D;document.documentElement.lang=l;
      for(const el of $$('[data-i]')){const x=el.dataset.x||'';el.textContent=fill(D[el.dataset.i],el.dataset.v,x[0]==='='?x.slice(1):D[x]||'')}
      for(const el of $$('[data-a]')){el.setAttribute('aria-label',D[el.dataset.a]);if(el.title)el.title=D[el.dataset.a]}
      $$('header nav:not(.lang) a').forEach((a,i)=>{a.textContent=D.menu[i];a.href='/'+l+['/','/classic/','/games/','/rules/'][i]});document.querySelector('header b a').href='/'+l+'/';
      for(const a of $$('a[data-l]'))a.href='/'+l+a.getAttribute('href').replace(/^\/(ko|zh|ja|vi|ru)\//,'/');
      for(const a of links)a.lang===l?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current');redraw()}};
  for(const a of $$('.lang a'))a.onclick=ev=>{if(ev.metaKey||ev.ctrlKey)return;ev.preventDefault();keep('lang',a.lang);say(a.lang)};
  const l=keep('lang');if(l&&l!=='en')say(l);
}

for(const v of $$('.v[data-total]')){
  const q=s=>v.querySelector(s),st=$$('[data-n]',v),T=+v.dataset.total,open=+v.dataset.open,r=q('input'),o=q('output'),mk=q('.mk'),wl=q('.wl'),wp=q('.wp'),mv=$$('.mv a'),bp=q('.bp'),
    e=wp?wp.dataset.e.split(',').map(x=>x===''?null:+x):[],icon=bp.querySelector('path'),PLAY=icon.getAttribute('d');let n=T,t=0,sp=1;
  const show=k=>{n=Math.max(0,Math.min(T,k));for(const s of st)s.style.display=+s.dataset.n<=n?'':'none';const l=st[n-1];
    mk.style.display=l?'':'none';if(l){mk.setAttribute('cx',l.dataset.x);mk.setAttribute('cy',l.dataset.y)}if(wl)wl.style.display=n===T?'':'none';
    r.value=n;o.textContent=n+' / '+T;if(wp)estimate(wp,e,T,n,W,+wp.dataset.w,true,open);
    mv.forEach((a,i)=>i===n-1?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'));
    const a=mv[n-1],b=a&&a.closest('.mv');if(b&&b.scrollHeight>b.clientHeight)b.scrollTop=a.offsetTop-b.offsetTop-b.clientHeight/2};
  const face=()=>{icon.setAttribute('d',t?'M6 4h4v16H6zM14 4h4v16h-4z':PLAY);bp.dataset.a=t?'pause':'play';bp.title=W[bp.dataset.a];bp.setAttribute('aria-label',bp.title)};
  const stop=()=>{clearInterval(t);t=0;face()},run=()=>{clearInterval(t);t=setInterval(()=>{show(n+1);if(n===T)stop()},900/sp);face()};
  const toggle=()=>{if(t)return stop();if(n===T)show(open);run()},go=k=>{stop();show(k)};redraw=()=>{show(n);face()};
  q('.b1').onclick=()=>go(0);q('.b2').onclick=()=>go(n-1);q('.b3').onclick=()=>go(n+1);bp.onclick=toggle;r.oninput=()=>go(+r.value);
  q('.bs').onclick=ev=>{sp=sp===1?2:sp===2?4:1;ev.currentTarget.textContent=sp+'×';if(t)run()};
  q('.bn').onclick=ev=>{const on=v.classList.toggle('nn');ev.currentTarget.setAttribute('aria-pressed',!on)};
  document.addEventListener('keydown',ev=>{if(ev.metaKey||ev.ctrlKey||ev.altKey||/^(SELECT|TEXTAREA)$/.test(ev.target.tagName))return;const d={ArrowLeft:-1,ArrowRight:1}[ev.key];
    if(d){ev.preventDefault();go(n+d)}else if(ev.key===' '&&!/^(BUTTON|A)$/.test(ev.target.tagName)){ev.preventDefault();toggle()}});
  // Move numbers in the list, the graph note and the address (…/#44) all lead to that move.
  document.addEventListener('click',ev=>{const a=ev.target.closest('a[href^="#"]');if(a&&/^#\d+$/.test(a.hash)){ev.preventDefault();go(+a.hash.slice(1));history.replaceState(null,'',a.hash)}});
  const gw=q('.gw'),tip=q('.tip');if(gw&&tip){gw.onpointermove=ev=>{const b=gw.getBoundingClientRect(),k=Math.max(1,Math.min(T,Math.round((ev.clientX-b.left)/b.width*T))),x=e[k-1];tip.hidden=false;tip.textContent=k+': '+(k<=open?W.fo:x==null?W.na:outlook(x,W));{tip.style.left=Math.max(12,Math.min(88,k/T*100))+'%'}};gw.onpointerleave=()=>tip.hidden=true}
  q('.vc').hidden=false;q('.kb').hidden=false;const h=+location.hash.slice(1);show(h>0?h:T);
}

// Engine and opponent filter on game lists. The address keeps the choice: /games/#rapfi+mintaka
{const f=document.getElementById('ef'),g=document.getElementById('eo'),c=document.getElementById('ec');if(g){
  const rows=$$('.gt tbody tr').map(r=>[r,r.dataset.e.split(' ')]),apply=save=>{const a=f?f.value:'',b=g.value;let n=0;for(const [r,p] of rows){const ok=(!a||p.includes(a))&&(!b||p.includes(b));r.hidden=!ok;n+=ok}
    c.textContent=c.dataset.t.replace('{n}',n.toLocaleString(here));if(save&&f)history.replaceState(null,'','#'+[a,b].filter(Boolean).join('+'))};
  const read=()=>{if(!f)return;const [a='',b='']=decodeURIComponent(location.hash.slice(1)).split('+'),has=x=>[...f.options].some(o=>o.value===x);f.value=has(a)?a:'';g.value=has(b)?b:'';apply()};
  if(f)f.onchange=()=>apply(true);g.onchange=()=>apply(true);addEventListener('hashchange',read);read()}}
