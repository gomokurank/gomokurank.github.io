// Replay broadcast. The visitor's clock picks the game and move from a fixed schedule, so everyone sees the same position.
{
  const R=document.getElementById('live'),C=JSON.parse(R.dataset.live),T=JSON.parse(R.dataset.t),q=s=>R.querySelector(s),NS='http://www.w3.org/2000/svg',total=C.d.reduce((a,b)=>a+b,0),cache={};
  const el=(n,a,p)=>{const x=document.createElementNS(NS,n);for(const k in a)x.setAttribute(k,a[k]);p&&p.append(x);return x},P=v=>36+v*24;
  const load=k=>cache[k]??=fetch('/live/'+k+'.json').then(r=>{if(!r.ok)throw 0;return r.json()}).catch(()=>{delete cache[k];return null});
  const st=q('.st'),mk=q('.mk'),ew=q('.ew'),names=R.querySelectorAll('.vh span');let cur=0,shown=0,busy=false;
  const won=g=>g.r?T.won.replace('{x}',C.names[g.r===1?g.b:g.w]):T.draw;
  const start=g=>{cur=g.n;shown=0;st.replaceChildren();[g.b,g.w].forEach((n,i)=>{const s=names[i];s.replaceChildren(s.querySelector('i'),C.names[n]+' ');const r=document.createElement('small');r.textContent=C.elo[n];s.append(r)});q('.op').href=g.u;q('.b').setAttribute('aria-label',C.names[g.b]+' – '+C.names[g.w])};
  const draw=(g,n)=>{
    while(shown<n){const m=g.m[shown++],x=P(m%15),y=P(m/15|0),b=shown%2,s=el('g',{'class':shown===n&&n>g.o?'new':''},st);el('circle',{cx:x,cy:y,r:11,fill:b?'#121413':'#fff',...(b?{}:{stroke:'#1b1409'})},s);
      const t=el('text',{x,y:y+3.6,'font-size':10,'font-weight':600,'text-anchor':'middle',fill:b?'#fff':'#121413'},s);t.textContent=shown;mk.setAttribute('cx',x);mk.setAttribute('cy',y)}
    const p=[];g.e.slice(0,n-g.o).forEach((v,j)=>{if(v!=null)p.push([(g.o+j)/(g.m.length-1)*400,40-v*.38])});ew.replaceChildren();
    const s=el('svg',{'class':'eg',viewBox:'0 0 400 80',preserveAspectRatio:'none','aria-hidden':'true'},ew);el('path',{d:'M0 40H400',stroke:'#8a6a2f','vector-effect':'non-scaling-stroke'},s);
    if(p.length>1)el('path',{d:'M'+p.map(a=>a.map(Math.round).join(' ')).join('L'),fill:'none',stroke:'#121413','stroke-width':2.5,'vector-effect':'non-scaling-stroke'},s);
    q('.mc').textContent=T.move.replace('{n}',n);q('.rs').textContent=n===g.m.length?won(g):'\u00a0'};
  const tick=async()=>{if(busy||document.hidden)return;busy=true;try{
    let t=Date.now()/1000%total,k=0;while(k<C.d.length-1&&t>=C.d[k])t-=C.d[k++];
    const L=await load(k);if(!L)return;let i=0;while(i<L.length-1&&t>=L[i].d)t-=L[i++].d;
    const g=L[i],n=Math.max(g.o,Math.min(g.m.length,g.o+Math.floor((t-C.o)/C.m)+1));
    if(g.n!==cur||n<shown)start(g);if(n!==shown||!ew.firstChild)draw(g,n);
    let x=L[i+1];if(!x){const M=await load((k+1)%C.d.length);x=M&&M[0]}
    if(x){const s=Math.max(0,Math.ceil(g.d-t));q('.nx').textContent=T.nxt+': '+C.names[x.b]+' – '+C.names[x.w]+' ('+(s/60|0)+':'+String(s%60).padStart(2,'0')+')'}
  }finally{busy=false}};
  tick();setInterval(tick,500);document.addEventListener('visibilitychange',tick);
}
