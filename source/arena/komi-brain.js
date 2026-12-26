// Gomocup-protocol front for the public Komi web engine 1.0.0 (WebAssembly, one thread).
const fs=require('fs'),K=process.env.KOMI_DIR+'/',M=require(K+'engine.js'),{createB1}=require(K+'b1core.js');
(async()=>{const say=s=>process.stdout.write(s+'\n');let E,B,n=0,turn=1000,me=0,inB=false,list=[];
 const go=()=>{const s=n%2?2:1;E.setPosition(B,s);const r=E.search(Math.max(50,turn-50),n);say(`MESSAGE value ${r.value.toFixed(3)} evals ${r.evals}`);B[r.action]=s;n++;say(`${r.action%15},${Math.floor(r.action/15)}`)};
 let q=Promise.resolve();const line=async l=>{l=l.trim();let m;
  if(inB){if(l==='DONE'){inB=false;B=new Array(225).fill(0);n=list.length;list.forEach(([x,y],i)=>B[y*15+x]=1+i%2);go()}else list.push(l.split(',').map(Number));return}
  if(l.startsWith('START')){E=await createB1(M,fs.readFileSync(K+'models/a0-s0.lnw'),fs.readFileSync(K+'models/c64-s0.lnw'));B=new Array(225).fill(0);n=0;say('OK')}
  else if(m=l.match(/^INFO timeout_turn (\d+)/))turn=+m[1];else if(l==='BOARD'){inB=true;list=[]}else if(l==='BEGIN')go();
  else if(m=l.match(/^TURN (\d+),(\d+)/)){B[m[2]*15+ +m[1]]=n%2?2:1;n++;go()}else if(l==='ABOUT')say('name="Komi", version="web 1.0.0"');else if(l==='END')process.exit(0)};
 require('readline').createInterface({input:process.stdin}).on('line',l=>q=q.then(()=>line(l)));})();
