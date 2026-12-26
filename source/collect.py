#!/usr/bin/env python3
"""Checks raw arena games and writes data/games.json. Usage: collect.py GAMES_JSONL OPENINGS_JSON REFEREE_DIR
Replays every game a second time from its move list, and keeps only openings that every pair has finished."""
import itertools,json,math,os,re,sys
sys.path.insert(0,sys.argv[3])
from renju.game import Game
P=dict(id="x",board_size=15,move_limit_draw=200,move_count_origin="include_opening",forbidden_move_result="loss",move_limit_tiebreak="win_first")
ENG=["rapfi","rustgomoku","tengen","slowrenju","xl","pela","komi"]
PAIRS=[p for a,b in itertools.combinations(ENG,2) for p in((a,b),(b,a))]
def ev(name,m):
    """The engine's own evaluation, -100..100 from its side, or None if it does not report one."""
    f=lambda c:round(100*math.tanh(c/400))
    if name=="rapfi":
        x=re.search(r"Eval ([+-]?)(M?)(\d+)",m)
        if x:return (-100 if x[1]=="-" else 100) if x[2] else f(int(x[1]+x[3]))
    if name=="tengen":
        x=re.search(r"\b(ev|mate) (-?\d+)",m)
        if x:return (100 if int(x[2])>0 else -100) if x[1]=="mate" else f(int(x[2]))
    if name=="komi":
        x=re.search(r"value (-?[\d.]+)",m)
        if x:return round(100*float(x[1]))
raw={(g["family"],g["black"],g["white"]):g for g in map(json.loads,open(sys.argv[1]))};bad=0
for k,g in raw.items():
    n=g["opening"];x=Game(P,[(m,1+i%2) for i,m in enumerate(g["moves"][:n])]);r=None
    for m in g["moves"][n:]:
        assert r is None,k;r=x.play(m)
    if g["result"]["reason"] in("timeout","crash","illegal"):ok=r is None
    else:ok=r is not None and {None:0,"black":1,"white":2}[r.winner]==g["result"]["winner"] and r.reason==g["result"]["reason"]
    if not ok:bad+=1;print("MISMATCH",k,g["result"],r)
if bad:sys.exit(1)
out=[]
ops=json.load(open(sys.argv[2]))
for o,(fam,_) in enumerate(ops):
    if not all((fam,a,b) in raw for a,b in PAIRS):continue
    for p,(a,b) in enumerate(PAIRS):
        g=raw[fam,a,b];n=g["opening"]
        out.append(dict(no=o*len(PAIRS)+p+1,opening_no=o+1,black=a,white=b,opening=n,moves=g["moves"],ms=[i[0] for i in g["info"]],
          eval=[(None if v is None else v if (n+j)%2==0 else -v) for j,i in enumerate(g["info"]) for v in[ev(a if (n+j)%2==0 else b,i[1])]],
          winner=g["result"]["winner"],reason=g["result"]["reason"],date=g["date"]))
d=os.path.dirname(os.path.abspath(__file__))+"/data";os.makedirs(d,exist_ok=True)
json.dump(out,open(d+"/games.json","w"),separators=(",",":"));print("checked",len(raw),"kept",len(out),"games from",len(out)//len(PAIRS),"openings")
