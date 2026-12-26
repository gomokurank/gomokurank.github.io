"""Run after build.py. Validate public outputs and regression cases."""
from pathlib import Path
import json,sys,re
from urllib.parse import urlsplit
from checks import require,check,check_failure
from freeze import canonical

src=Path(__file__).parent
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
load=lambda p:json.loads(p.read_text(encoding="utf8"))
d=load(root/'data/games.json')
games=d["games"]
require(games==load(src/'data/games.json'),"source mismatch")
require(d["ratings"]==load(src/'data/baseline.json'),"published season 0 ratings or intervals changed")
ops=load(src/'arena/openings.json')
check(games,ops,d["engines"])
require(canonical([0,1,15])==canonical([14,13,29]),"symmetry")
for args in [
    ([0], "illegal", 2, 4),
    ([], "timeout", 2, 1900),
    ([0],"illegal",1,2,dict(side=2,attempt=[1,1],cause="occupied",ms=2,reason="illegal"))]:
    try: check_failure(*args)
    except ValueError: continue
    raise ValueError("accepted bad failure")
check_failure([0],"illegal",1,2,dict(side=2,attempt=[0,0],cause="occupied",ms=2,reason="illegal"))
pairs=load(root/'data/paired.json')
require(pairs['rustgomoku+rapfi']==[28.3,-13,71.2,18,15,15],"top pair")
require(len(pairs)==110,"pair count")
for key,(v,lo,hi,w,x,l) in pairs.items():
    require(w+x+l==48 and pairs['+'.join(key.split('+')[::-1])]==[-v,-hi,-lo,l,x,w],key)
pages=list(root.rglob("*.html"))
require(len(pages)==2725,("pages",len(pages)))
seen=set()
for p in pages:
    html=p.read_text(encoding="utf8")
    m=re.search(r'data-e="([0-9,]+)"',html)
    total=re.search(r'data-total="(\d+)"',html)
    if m and total: require(len(m[1].split(','))==int(total[1]),p)
    for url in re.findall(r'(?:href|src)="([^"]+)"',html):
        if not url.startswith("/") or url in seen:continue
        seen.add(url)
        f=root/urlsplit(url).path.lstrip('/')
        require((f/'index.html' if f.is_dir() else f).is_file(),(p,url))
for path in (root/'live').glob("*.json"):
    for g in load(path): require(len(g["m"])==len(g["e"]),g["n"])
print(f"PASS {len(games)} games, {sum(len(g['moves']) for g in games)} plies, {len(pages)} pages, {len(seen)} internal links, {len(pairs)} comparisons")


# Check the public commitment and the frozen rules and generator.
import hashlib
commitment=load(root/'season1/commitment.json')
require(commitment['count']==100 and commitment['sha256']=='ba3010970df18037e5ff427f92f9f158dfd3a109262ba555ee1c4ee4c43be412','season 1 lock')
for file in ['season1/rules.md','season1/charter.md','source/season1.py']:
    content=((src.parent if file.startswith("source/") else root)/file).read_bytes().replace(b'\r\n',b'\n')
    require(hashlib.sha256(content).hexdigest()==commitment['inputs_lf_sha256'][file],file)
require(not any((root/'season1'/f).exists() for f in ('seed.bin','openings.json')),'private files')
