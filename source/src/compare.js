{
  const box=document.querySelector('.compare'), q=s=>box.querySelector(s);
  const pairs=JSON.parse(box.dataset.pairs), labels=JSON.parse(box.dataset.labels);
  const [a,b]=box.querySelectorAll('select'), link=q('a'), base=link.pathname;
  const signed=n=>(n>0?'+':'')+n.toFixed(1);
  function show(){
    for(const [left,right] of [[a,b],[b,a]])
      for(const o of left.options)o.disabled=o.value===right.value;
    const key=a.value+'+'+b.value;
    const [gap,lo,hi,w,d,l]=pairs[key];
    q('output').textContent=signed(gap);
    q('.outcome span').textContent=labels[lo<=0&&hi>=0?0:1];
    q('.values span b').textContent=signed(lo)+' … '+signed(hi);
    link.href=base+'#'+key;
    link.querySelector('b').textContent=[w,d,l].join('–');
    const limit=Math.max(100,Math.ceil(Math.max(Math.abs(lo),Math.abs(hi),Math.abs(gap))/100)*100);
    const chart=q('.interval'),pos=n=>(50+46*n/limit)+'%';
    chart.style.setProperty('--lo',pos(lo));
    chart.style.setProperty('--hi',pos(hi));
    chart.style.setProperty('--point',pos(gap));
    chart.dataset.left='−'+limit;
    chart.dataset.right='+'+limit;
  }
  a.onchange=b.onchange=show;
  show();
}
