#!/usr/bin/env python3
"""Checks raw arena games and writes data/games.json. Usage: collect.py GAMES_JSONL OPENINGS_JSON REFEREE_DIR
Replays every game a second time from its move list, and keeps only openings that every pair has finished."""
import hashlib,itertools,json,math,os,re,sys
from pathlib import Path
sys.path.insert(0,sys.argv[3])
from renju.game import Game
from checks import check_failure,require,check
P=dict(id="x",board_size=15,move_limit_draw=200,move_count_origin="include_opening",forbidden_move_result="loss",move_limit_tiebreak="win_first")
ENG=["rapfi","rustgomoku","tengen","slowrenju","xl","pela","komi"]
NEW=["komi2","pentazen","mintaka","carbon","monas"]   # joined after the first seven had finished; numbered after them so that game addresses never change
GONE={"komi"}   # withdrawn engines: their games are left out, and the other games keep their numbers
def both(ps):return [p for a,b in ps for p in((a,b),(b,a))]
PAIRS=both(itertools.combinations(ENG,2));LATE=both(p for p in itertools.combinations(ENG+NEW,2) if not set(p)<=set(ENG))
def ev(name,m):
    """The engine's own evaluation, -100..100 from its side, or None if it does not report one."""
    f=lambda c:round(100*math.tanh(c/400))
    if name=="rapfi":
        x=re.search(r"Eval ([+-]?)(M?)(\d+)",m)
        if x:return (-100 if x[1]=="-" else 100) if x[2] else f(int(x[1]+x[3]))
    if name=="tengen":
        x=re.search(r"\b(ev|mate) (-?\d+)",m)
        if x:return (100 if int(x[2])>0 else -100) if x[1]=="mate" else f(int(x[2]))
    if name=="pentazen":
        x=re.search(r"\bev ([+-]?)([v^]?)(\d+) nd (\d+)",m)
        if x and x[4]!="1":return (-100 if x[1]=="-" else 100) if x[2] else f(int(x[1]+x[3]))
    if name=="carbon":
        x=re.search(r"\beval (-?\d+)",m)
        if x:return f(int(x[1]))
    if name=="komi2":
        x=re.search(r"visits [1-9]\d* winrate ([\d.]+)",m)
        if x:return round(200*float(x[1])-100)
    if name=="komi":
        x=re.search(r"value (-?[\d.]+)",m)
        if x:return round(100*float(x[1]))
raw={}
bad=0
ops=json.load(open(sys.argv[2]))
for g in map(json.loads,open(sys.argv[1])):
    k=g["family"],g["black"],g["white"]
    require(k not in raw,("duplicate",k))
    raw[k]=g
    require(dict(ops)[k[0]]==g["moves"][:g["opening"]],k)
if "--legacy" not in sys.argv[4:]:
    runs={g.get("run") for g in raw.values()}
    require(len(runs)==1 and None not in runs,"Missing or mixed provenance")
    key=runs.pop()
    require(re.fullmatch(r"[a-f0-9]{64}",key),"bad run id")
    manifest=Path(sys.argv[1]).with_name("run-"+key+".json").read_bytes()
    require(hashlib.sha256(manifest).hexdigest()==key,"manifest mismatch")
    metadata=json.loads(manifest)
    require(hashlib.sha256(Path(sys.argv[2]).read_bytes()).hexdigest()==metadata["files"]["openings.json"],"openings changed")
    for name,digest in metadata["referee"].items():
        root=(Path(sys.argv[3])/"renju").resolve()
        f=(root/name).resolve()
        require(f.is_relative_to(root) and hashlib.sha256(f.read_bytes()).hexdigest()==digest,"referee changed")
for k,g in raw.items():
    n=g["opening"];x=Game(P,[(m,1+i%2) for i,m in enumerate(g["moves"][:n])]);r=None
    for m in g["moves"][n:]:
        require(r is None,k);r=x.play(m)
    if g["result"]["reason"] in("timeout","crash","illegal"):
        details=g.get("failure")
        require(details is not None or "--legacy" in sys.argv[4:],"Missing evidence, use --legacy only for archived records")
        check_failure(g["moves"],g["result"]["reason"],g["result"]["winner"],g["info"][-1][0],details)
        ok=r is None
    else:ok=r is not None and {None:0,"black":1,"white":2}[r.winner]==g["result"]["winner"] and r.reason==g["result"]["reason"]
    if not ok:bad+=1;print("MISMATCH",k,g["result"],r)
if bad:sys.exit(1)
out=[]
start=0
for group in(PAIRS,LATE):
    for o,(fam,_) in enumerate(ops):
        if not all((fam,a,b) in raw for a,b in group if not {a,b}&GONE):continue
        for p,(a,b) in enumerate(group):
            if {a,b}&GONE:continue
            g=raw[fam,a,b];n=g["opening"]
            out.append(dict(no=start+o*len(group)+p+1,opening_no=o+1,black=a,white=b,opening=n,moves=g["moves"],ms=[i[0] for i in g["info"]],
              eval=[(None if v is None else v if (n+j)%2==0 else -v) for j,i in enumerate(g["info"]) for v in[ev(a if (n+j)%2==0 else b,i[1])]],
              winner=g["result"]["winner"],reason=g["result"]["reason"],date=g["date"]))
            for key in ("failure","run","peak_rss_kib","core"):
                if g.get(key) is not None:out[-1][key]=g[key]
    start+=len(ops)*len(group)
check(out,ops,set(ENG+NEW)-GONE)
d=os.path.dirname(os.path.abspath(__file__))+"/data";os.makedirs(d,exist_ok=True)
json.dump(out,open(d+"/games.json","w"),separators=(",",":"));print("checked",len(raw),"kept",len(out),"games from",len({g["opening_no"] for g in out}),"openings")
