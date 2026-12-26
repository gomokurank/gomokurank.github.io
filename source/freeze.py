"""Pre-register candidate opening sets. Never overwrite an existing lock."""
import hashlib,json,sys
from pathlib import Path
from checks import replay, require

def canonical(moves):
    def variants():
        for swap in (False,True):
            for flip in (False,True):
                for mirror in (False,True):
                    def transform(m):
                        y,x=divmod(m,15)
                        if swap: x,y=y,x
                        return (14-y if flip else y)*15+(14-x if mirror else x)
                    yield tuple(sorted((i%2,transform(m)) for i,m in enumerate(moves)))
    return min(variants())

def lock(new,previous):
    known={canonical(m) for _,m in previous}
    ids={i for i,_ in previous}
    require(len(new)>=24,"need at least 24 openings")
    for i,m in new:
        require(i not in ids and len(m) in (6,8,10) and replay(m) is None,i)
        key=canonical(m)
        require(key not in known,("repeat or symmetry",i))
        ids.add(i)
        known.add(key)
    return hashlib.sha256(json.dumps(new,separators=(',',':')).encode()).hexdigest()

if __name__=='__main__':
    source,output=map(Path,sys.argv[1:])
    new=json.loads(source.read_text())
    old=json.loads(Path(__file__).with_name('arena').joinpath('openings.json').read_text())
    with_digest={'sha256':lock(new,old),'count':len(new),'excluded':'season 0 final opening boards modulo D4'}
    with output.open('x') as f: json.dump(with_digest,f,indent=2)

