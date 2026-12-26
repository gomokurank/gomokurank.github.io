"""Local evidence only. Do not publish paths, process logs or private files."""
import hashlib,json,platform,sys
from pathlib import Path

def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def freeze(root, engines, referee, commands, buildfile):
    def files(p):
        return {str(f.relative_to(p)):digest(f) for f in sorted(p.rglob('*'))
                if f.is_file() and '__pycache__' not in f.parts and '.git' not in f.parts}
    home=Path(__file__).parent
    info=dict(platform=platform.platform(),python=sys.version,artifacts=files(Path(engines)),
              referee=files(Path(referee)/'renju'),commands=commands,
              files={p.name:digest(p) for p in home.iterdir() if p.suffix in {'.cpp','.h','.py'} or p.name=='openings.json'},
              memory_request_bytes=367001600,os_memory_cap=False,turn_ms=1000,loss_ms=2000)
    if not info['artifacts'] or 'game.py' not in info['referee']:
        raise ValueError('Missing engine artifacts or referee')
    if buildfile:
        build=json.loads(Path(buildfile).read_text())
        for name in commands:
            for k in ('revision','compiler','command'):
                if not build[name].get(k): raise ValueError((name,k))
        info['build']=build
    else: raise ValueError('Set ARENA_BUILD_JSON for all engines before playing')
    data=json.dumps(info,sort_keys=True,indent=2).encode()
    key=hashlib.sha256(data).hexdigest()
    (Path(root)/('run-'+key+'.json')).write_bytes(data)
    return key

