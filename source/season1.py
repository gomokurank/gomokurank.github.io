"""Reproduce and check the Season 1 commitment. No engines or matches."""
import collections, hashlib, json, random, secrets, sys
from pathlib import Path
from checks import replay, require, judge
from freeze import canonical, lock

ROOT = Path(__file__).resolve().parents[1]
OLD = json.loads((ROOT/'source/arena/openings.json').read_text())
GAMES = json.loads((ROOT/'source/data/games.json').read_text())
MANIFEST = ROOT/'season1/commitment.json'
def digest(data):
    return hashlib.sha256(data).hexdigest()

def pack(data):
    return json.dumps(data,separators=(',',':')).encode()

def distance(a,b):
    return max(abs(a%15-b%15),abs(a//15-b//15))

def windows(length):
    for x in range(15):
        for y in range(15):
            for dx,dy in ((1,0),(0,1),(1,1),(1,-1)):
                if 0<=x+(length-1)*dx<15 and 0<=y+(length-1)*dy<15:
                    yield frozenset(x+15*y+k*(dx+15*dy) for k in range(length))

FIVES=list(windows(5))
SIXES=[(s,s-{min(s),max(s)}) for s in windows(6)]
FIRST={canonical(g['moves'][:6]) for g in GAMES}
PRIOR={canonical(g['moves'][:n]) for g in GAMES for n in (6,8,10) if len(g['moves'])>=n}

def quiet(moves):
    # Require several live two-stone windows per side. Reject open threes,
    # existing fours, immediate open fours and potential double-four attacks.
    scores=[]
    for c in (0,1):
        own=set(moves[c::2])
        opp=set(moves[1-c::2])
        threats=collections.defaultdict(set)
        score=0
        for line in FIVES:
            if not line.isdisjoint(opp): continue
            count=len(line & own)
            if count>=4: return False
            if count==3:
                for x in line-own:
                    threats[x].add(line & own)
            score+=int(count==2)+4*int(count==3)
        if any(len(groups)>1 for groups in threats.values()): return False
        if any(s.isdisjoint(opp) and len(s&own)==3 and len(mid&own)==3 for s,mid in SIXES): return False
        scores.append(score)
    return min(scores)>=2 and max(scores)<=2*min(scores)

def generate(seed):
    rng=random.Random(int.from_bytes(seed,'big'))
    out=[]
    seen=set(FIRST)
    for second in (97,96):
        triples={}
        for m in range(225):
            if distance(m,112)<=2 and m not in (112,second):
                t=[112,second,m]
                triples.setdefault(canonical(t),t)
        families=list(triples.values())
        require(len(families)==13,'family count')
        rng.shuffle(families)
        sizes=[6]*17+[8]*16+[10]*17
        rng.shuffle(sizes)
        for i,n in enumerate(sizes):
            for _ in range(10000):
                a=families[i%13].copy()
                while len(a)<n:
                    candidates=[x for x in range(225) if distance(x,112)<=4 and x not in a
                                and min(distance(x,y) for y in a)==1
                                and sum(distance(x,y)<=2 for y in a)>=2]
                    weights=[1+sum(distance(x,y)==1 for y in a) for x in candidates]
                    a.extend(rng.choices(candidates,weights=weights))
                if canonical(a[:6]) in seen or canonical(a) in PRIOR or not quiet(a) or replay(a): continue
                seen.add(canonical(a[:6]))
                out.append(a)
                break
            else: raise ValueError('candidate limit')
    rng.shuffle(out)
    return [[f'S1-{i:03}',a] for i,a in enumerate(out,1)]

def manifest(seed,ops):
    require(len(seed)==32 and len(ops)==100,'wrong size')
    moves=[a for _,a in ops]
    require(len({canonical(a[:6]) for a in moves})==100,'shared prefix')
    require(all(canonical(a[:6]) not in FIRST and canonical(a) not in PRIOR and quiet(a) for a in moves),'screen')
    require(all(a[0]==112 and all(type(m) is int and 0<=m<225 for m in a) for a in moves),'bad move')
    groups=collections.Counter(canonical(a[:3]) for a in moves)
    require(len(groups)==26 and set(groups.values())=={3,4},'family coverage')
    for second in (97,96):
        require(collections.Counter(len(a) for a in moves if a[1]==second)=={6:17,8:16,10:17},'stratum')
    paths=['source/season1.py','source/freeze.py','source/checks.py','source/arena/openings.json',
           'source/data/games.json','season1/rules.md','season1/charter.md']
    return dict(season=1,version=1,count=len(ops),sha256=lock(ops,OLD),seed_sha256=digest(seed),
                plies={'6':34,'8':32,'10':34},families=26,straight=50,diagonal=50,
                inputs_lf_sha256={p:digest((ROOT/p).read_bytes().replace(b'\r\n',b'\n')) for p in paths})

if __name__=='__main__':
    mode,folder=sys.argv[1:]
    folder=Path(folder).resolve()
    if mode=='seal':
        require(not MANIFEST.exists() and not folder.is_relative_to(ROOT),'use a private directory and never reseal')
        with (folder/'seed.bin').open('xb') as f: f.write(secrets.token_bytes(32))
    seed=(folder/'seed.bin').read_bytes()
    ops=generate(seed)
    data=manifest(seed,ops)
    if mode=='seal':
        with (folder/'openings.json').open('xb') as f: f.write(pack(ops))
        with MANIFEST.open('x',encoding='utf8',newline='\n') as f: json.dump(data,f,indent=2)
    require(mode in ('seal','verify') and data==json.loads(MANIFEST.read_text()),'manifest mismatch')
    require((folder/'openings.json').read_bytes()==pack(ops),'opening mismatch')
    print('Verified',data['count'],data['sha256'])

