const fs=require('fs'),vm=require('vm'),assert=require('assert');
const root='./',src=fs.readFileSync(root+'source/src/board.js','utf8').split('// Page words')[0],run=vm.createContext({document:{},console});
vm.runInContext(src,run);
const nodes={},w={querySelectorAll:()=>[],querySelector:s=>nodes[s]??={textContent:'',hidden:false,style:{setProperty(){}},setAttribute(){}}},T={black:'Black',white:'White',fo:'Opening',na:'Unavailable',draw:'Draw',won:'{x} won',even:'Even',ahd:'{x} ahead'};
for(const [n,e,win,expect,hidden] of [[10,Array(20).fill(0),2,'Opening',true],[11,Array(20).fill(0),2,'White ahead',false],[12,Array(20).fill(null),0,'Unavailable',true],[20,Array(20).fill(100),2,'White won',true],[20,Array(20).fill(100),0,'Draw',true],[11,Array(20).fill(50),0,'Even',false]]){
 run.estimate(w,e,20,n,T,win,true,10);
 assert.equal(nodes['.vd'].textContent,expect);assert.equal(nodes['.wb'].hidden,hidden);assert.equal(nodes['.pb'].textContent,'');assert.equal(nodes['.pw'].textContent,'');
 if(n===10){assert.equal(nodes['.cu'].hidden,true);assert.equal(nodes['.ar'].textContent,'')}
}
const langs=JSON.parse(fs.readFileSync(root+'ui.json','utf8'));
for(const v of Object.values(langs))for(const k of ['est','fo','na','eg'])assert(v[k],k);
console.log('PASS opening, extreme evaluation, unavailable assessment, actual result, draw, even and 6 translations');

