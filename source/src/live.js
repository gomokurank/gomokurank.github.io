// Replay broadcast. The visitor's clock picks the game and move from a fixed schedule, so everyone sees the same position. Needs board.js.
{
  const R=document.getElementById('live'),C=JSON.parse(R.dataset.live),T=JSON.parse(R.dataset.t),q=s=>R.querySelector(s),NS='http://www.w3.org/2000/svg',total=C.d.reduce((a,b)=>a+b,0),cache={};
  const el=(n,a,p)=>{const x=document.createElementNS(NS,n);for(const k in a)x.setAttribute(k,a[k]);p&&p.append(x);return x},P=v=>36+v*24,name=i=>C.names[i].join(' ');
  const load=k=>cache[k]??=fetch('/live/'+k+'.json').then(r=>{if(!r.ok)throw 0;return r.json()}).catch(()=>{delete cache[k];return null});
  const st=q('.st'),mk=q('.mk'),wp=q('.wp'),pl=R.querySelectorAll('.pl');let cur=0,shown=0,busy=false;
  const won=g=>g.r?T.won.replace('{x}',name(g.r===1?g.b:g.w)):T.draw;
  // The rest of the panel describes the game drawn in the page, not the one on air.
  for(const x of R.querySelectorAll('.tnp,.tn,.tk'))x.remove();
  const start=g=>{cur=g.n;shown=0;st.replaceChildren();q('.wl')?.remove();[g.b,g.w].forEach((n,i)=>{pl[i].querySelector('.n0').textContent=C.names[n][0];pl[i].querySelector('.pn small').textContent=C.names[n][1];pl[i].querySelector('.pr').textContent=C.elo[n]});q('.op').href=g.u;q('.b').setAttribute('aria-label',name(g.b)+' – '+name(g.w))};
  const draw=(g,n)=>{
    while(shown<n){const m=g.m[shown++],x=P(m%15),y=P(m/15|0),b=shown%2,s=el('g',{'class':shown===n&&n>g.o?'new':''},st);el('circle',{cx:x+1.2,cy:y+1.8,r:11,fill:'#3b2708',opacity:.38},s);el('circle',{cx:x,cy:y,r:11,fill:b?'url(#gk)':'url(#gw)'},s);
      const t=el('text',{x,y:y+3.7,'font-size':10.5,'font-weight':650,'text-anchor':'middle',fill:b?'#fff':'#121413'},s);t.textContent=shown;mk.setAttribute('cx',x);mk.setAttribute('cy',y)}
    q('.wp>.sm').textContent=T.eg;estimate(wp,g.e,g.m.length,n,T,g.r,true,g.o);const end=n===g.m.length;
    if(end&&g.l&&!q('.wl')){const [a,b]=g.l;st.before(el('path',{'class':'wl',d:`M${P(a%15)} ${P(a/15|0)}L${P(b%15)} ${P(b/15|0)}`}))}
    q('.mc').textContent=T.move.replace('{n}',n);q('.rs').textContent=end?won(g):'\u00a0'};
  const tick=async()=>{if(busy||document.hidden)return;busy=true;try{
    let t=Date.now()/1000%total,k=0;while(k<C.d.length-1&&t>=C.d[k])t-=C.d[k++];
    const L=await load(k);if(!L)return;let i=0;while(i<L.length-1&&t>=L[i].d)t-=L[i++].d;
    const g=L[i],n=Math.max(g.o,Math.min(g.m.length,g.o+Math.floor((t-C.o)/C.m)+1));
    if(g.n!==cur||n<shown)start(g);if(n!==shown)draw(g,n);
    let x=L[i+1];if(!x){const M=await load((k+1)%C.d.length);x=M&&M[0]}
    if(x){const s=Math.max(0,Math.ceil(g.d-t));q('.nx').textContent=T.nxt+': '+name(x.b)+' – '+name(x.w)+' ('+(s/60|0)+':'+String(s%60).padStart(2,'0')+')'}
  }finally{busy=false}};
  tick();setInterval(tick,500);document.addEventListener('visibilitychange',tick);
}
