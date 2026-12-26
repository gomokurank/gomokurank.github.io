#!/usr/bin/env python3
"""Round robin over the Gomocup (Piskvork) protocol, refereed by the reference renju rules.
arena.py SLOTS MAX_OPENINGS. Resumable: finished games are skipped. One line per game in games.jsonl."""
import datetime,itertools,json,os,queue,subprocess,sys,threading,time
sys.path.insert(0,os.environ["RENJU_REFEREE"])  # folder holding the renju referee package
from provenance import freeze
from renju.game import Game,IllegalMove
B=os.environ["ENGINE_DIR"]+"/";H=os.path.dirname(os.path.abspath(__file__))+"/"
ENG={"rapfi":([B+"rapfi/pbrain-rapfi"],B+"rapfi"),"rustgomoku":([B+"pbrain-rustgomoku","--nnue-dir",B+"rapfi","--threads","1"],"/tmp"),"tengen":([B+"pbrain-tengen"],"/tmp"),"slowrenju":([B+"pbrain-slowrenju"],"/tmp"),"xl":([B+"pbrain-xl"],"/tmp"),"pela":([B+"pbrain-pela"],"/tmp"),# komi-omok 1.0.0 ("komi") was withdrawn on 26 December 2026
 # added on 26 December 2026, after the first seven had finished
 "komi2":(["python3",B+"komi2/komi2.py"],"/tmp"),"pentazen":([B+"pbrain-pentazen"],"/tmp"),"mintaka":([B+"pbrain-mintaka"],"/tmp"),"carbon":([B+"pbrain-carbon"],"/tmp"),"monas":([B+"pbrain-monas"],"/tmp")}
# Both engines of a game share one pinned core. They never think at the same time.
TURN,LIMIT=1000,2000   # engines are told 1 s a move; over 2 s on the wall clock loses
P=dict(id="arena",board_size=15,move_limit_draw=200,move_count_origin="include_opening",forbidden_move_result="loss",move_limit_tiebreak="win_first")
class Eng:
    def __init__(s,name,core):
        cmd,cwd=ENG[name];s.p=subprocess.Popen(["taskset","-c",str(core),"nice","-n","1"]+cmd,cwd=cwd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1,env={**os.environ,"OMP_NUM_THREADS":"1"});s.q=queue.Queue();threading.Thread(target=s._r,daemon=True).start()
    def rss(s):
        try:
            with open(f"/proc/{s.p.pid}/status") as f:
                return next(int(l.split()[1]) for l in f if l.startswith("VmHWM:"))
        except (OSError,StopIteration):return None
    def _r(s):
        for l in s.p.stdout:s.q.put(l.strip())
        s.q.put(None)
    def send(s,t):
        try:s.p.stdin.write(t+"\n");s.p.stdin.flush()
        except OSError:pass
    def until(s,f,sec):
        end=time.monotonic()+sec;msg=""
        while True:
            remaining=end-time.monotonic()
            if remaining<=0:return "timeout",msg
            try:l=s.q.get(timeout=remaining)
            except queue.Empty:return "timeout",msg
            if l is None:return "crash",msg
            r=f(l)
            if r is not None:return r,msg
            if l.startswith("MESSAGE"):msg=l[8:]
    def close(s):
        s.send("END")
        try:s.p.wait(1)
        except subprocess.TimeoutExpired:s.p.kill();s.p.wait()
def coord(l):
    a=l.split(",")
    return (int(a[0]),int(a[1])) if len(a)==2 and all(x.strip().removeprefix("-").isdigit() for x in a) else None
def play(fam,op,black,white,core=1):
    e={};g=Game(P,[(m,1+i%2) for i,m in enumerate(op)]);mv=list(op);info=[];res=None;fresh={1:1,2:1};last=None;failure=None
    try:
        for c in(1,2):
            e[c]=Eng(black if c==1 else white,core)
            e[c].send("START 15");r,_=e[c].until(lambda l:1 if l.startswith("OK") else None,30)
            if r!=1:raise RuntimeError(f"start failed {black if c==1 else white} {r}")
            for k,v in(("rule",4),("game_type",1),("timeout_turn",TURN),("timeout_match",1000000),("time_left",1000000),("max_memory",367001600)):e[c].send(f"INFO {k} {v}")
        while res is None:
            c=1+len(mv)%2;x=e[c];x.send("INFO time_left 1000000");
            if fresh[c]:txt="\n".join(["BOARD"]+[f"{m%15},{m//15},{1 if 1+i%2==c else 2}" for i,m in enumerate(mv)]+["DONE"]);fresh[c]=0
            else:txt=f"TURN {last%15},{last//15}"
            t=time.monotonic();x.send(txt);r,msg=x.until(coord,max(0,LIMIT/1000-(time.monotonic()-t)));elapsed=(time.monotonic()-t)*1000;ms=round(elapsed)
            if elapsed>LIMIT:r="timeout"
            if isinstance(r,str):
                failure=dict(side=c,ms=ms,reason=r,cause="stdout_eof" if r=="crash" else "deadline")
                res={"winner":3-c,"reason":r};info.append([ms,msg]);break
            idx=r[1]*15+r[0]
            try:
                if not(0<=r[0]<15 and 0<=r[1]<15):raise IllegalMove("off board")
                z=g.play(idx)
            except IllegalMove:
                failure=dict(side=c,ms=ms,reason="illegal",attempt=r,cause="bounds" if not(0<=r[0]<15 and 0<=r[1]<15) else "occupied")
                res={"winner":3-c,"reason":"illegal"};info.append([ms,msg]);break
            mv.append(idx);info.append([ms,msg]);last=idx
            if z:res={"winner":{None:0,"black":1,"white":2}[z.winner],"reason":z.reason}
    finally:
        rss={c:y.rss() for c,y in e.items()}
        for y in e.values():y.close()
    return dict(peak_rss_kib=rss,failure=failure,core=core,family=fam,black=black,white=white,opening=len(op),moves=mv,info=info,result=res,date=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
def main():
    slots,nop=int(sys.argv[1]),int(sys.argv[2]);out=H+"games.jsonl";ops=json.load(open(H+"openings.json"))[:nop]
    run=freeze(H,B,os.environ["RENJU_REFEREE"],ENG,os.getenv("ARENA_BUILD_JSON"))
    if os.path.exists(out) and any(json.loads(line).get("run")!=run for line in open(out)):
        raise ValueError("Run provenance changed. Archive previous games.jsonl first.")
    done={(g["family"],g["black"],g["white"]) for g in map(json.loads,open(out))} if os.path.exists(out) else set();Q=queue.Queue();lock=threading.Lock()
    for f,m in ops:
        for a,b in itertools.combinations(ENG,2):
            for x,y in((a,b),(b,a)):
                if (f,x,y) not in done:Q.put((f,m,x,y))
    def work(core):
        while True:
            try:j=Q.get_nowait()
            except queue.Empty:return
            try:r=play(*j,core)
            except Exception as ex:
                with lock:open(H+"errors.log","a").write(f"{j[0]} {j[2]} {j[3]} {ex!r}\n")
                continue
            with lock:
                with open(out,"a") as fh:fh.write(json.dumps(dict(r,run=run),separators=(",",":"))+"\n")
    T=[threading.Thread(target=work,args=(1+i,)) for i in range(slots)]
    for t in T:t.start()
    for t in T:t.join()
    finished={(g["family"],g["black"],g["white"]) for g in map(json.loads,open(out))} if os.path.exists(out) else set()
    if any((f,a,b) not in finished for f,_ in ops for a,b in itertools.permutations(ENG,2)):
        sys.exit("Incomplete run, check errors.log")
    print("done")
if __name__=="__main__":main()
