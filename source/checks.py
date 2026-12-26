"""Independent 15x15 season replay, no installed referee or engine required."""
from itertools import permutations

FAIL = {"illegal", "timeout", "crash"}

def require(ok, detail):
    if not ok:
        raise ValueError(detail)

def lines(m):
    r,c = divmod(m,15)
    for dr,dc in ((1,0),(0,1),(1,1),(1,-1)):
        yield [15*(r+i*dr)+c+i*dc if 0<=r+i*dr<15 and 0<=c+i*dc<15 else 225 for i in range(-5,6)]

AXES = [list(lines(i)) for i in range(225)]

def judge(board,m,color):
    runs=[]
    for line in AXES[m]:
        n=1
        for step in (-1,1):
            for k in range(1,6):
                if board[line[5+k*step]]!=color: break
                n+=1
        runs.append(n)
    if 5 in runs: return color,"five"
    if max(runs)>5: return 2, "forbidden_overline" if color==1 else "overline_win"
    if color==2: return
    fours=set()
    threes={}
    for line in AXES[m]:
        for i in range(1,6):
            cells=line[i:i+5]
            own=tuple(x for x in cells if board[x]==1)
            if len(own)==4 and board[line[i-1]]!=1 and board[line[i+5]]!=1 and any(board[x]==0 for x in cells):
                fours.add(own)
        for i in range(2,6):
            if board[line[i-1]] or board[line[i+4]] or board[line[i-2]]==1 or board[line[i+5]]==1: continue
            cells=line[i:i+4]
            own=tuple(x for x in cells if board[x]==1)
            if len(own)==3:
                for x in cells:
                    if not board[x]: threes.setdefault(own,set()).add(x)
    if len(fours)>1: return 2,"forbidden_double_four"
    if len(threes)<2: return
    real=0
    for candidates in threes.values():
        for x in candidates:
            board[x]=1
            valid=judge(board,x,1) is None
            board[x]=0
            if valid:
                real+=1
                if real>=2: return 2,"forbidden_double_three"
                break

def replay(moves):
    board=[0]*225+[3]
    result=None
    for i,m in enumerate(moves):
        require(not result and type(m) is int and 0<=m<225 and not board[m],("bad move",i+1,m))
        board[m]=1+i%2
        result=judge(board,m,board[m])
        if not result and i==199: result=(0,"move_limit")
    return result

def check_failure(moves,reason,winner,ms,details=None):
    side=1+len(moves)%2
    require(winner==3-side and (reason!="timeout" or ms>=2000),"failure side or clock")
    if details is None: return  # archived season only
    require(details["side"]==side and details["ms"]==ms and details["reason"]==reason,"failure metadata")
    if reason=="illegal":
        x,y=details["attempt"]
        require(type(x) is int and type(y) is int,"coordinate type")
        cause="bounds" if not (0<=x<15 and 0<=y<15) else "occupied" if y*15+x in moves else None
        require(cause and details["cause"]==cause,"illegal move evidence")
    elif reason=="timeout":
        require(details["cause"]=="deadline","deadline")
    elif reason=="crash":
        require(details["cause"]=="stdout_eof","missing EOF")

def check(games,ops,ids):
    expected={(i,a,b) for i in range(1,len(ops)+1) for a,b in permutations(ids,2)}
    nos=set()
    for g in games:
        n=g["no"]
        key=g["opening_no"],g["black"],g["white"]
        require(key in expected and n not in nos,("duplicate or unknown",key,n))
        nos.add(n)
        expected.remove(key)
        moves=g["moves"]
        op=ops[key[0]-1][1]
        require(g["opening"]==len(op) and moves[:len(op)]==op,n)
        reason=g["reason"]
        failed=reason in FAIL
        require(len(g["eval"])==len(g["ms"])==len(moves)-len(op)+failed,n)
        require(all(type(v) is int and v>=0 for v in g["ms"]) and all(v is None or -100<=v<=100 for v in g["eval"]),n)
        result=replay(moves)
        if failed: check_failure(moves,reason,g["winner"],g["ms"][-1],g.get("failure"))
        require(result==(None if failed else (g["winner"],reason)),(n,result,reason))
    require(not expected,("missing",len(expected)))

