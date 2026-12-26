#!/usr/bin/env python3
"""Builds the whole static site from data/games.json. Usage: build.py OUT_DIR
Change BASE if the site moves to another address."""
import csv,html,json,math,os,random,re,shutil,sys
BASE="https://gomokurank.github.io/";REPO="https://github.com/gomokurank/gomokurank.github.io"
KOMI="https://nasser-lim.github.io/komi-omok/";NAME="Gomoku Rank";GOMOCUP="https://gomocup.org/static/tournaments/2026/results/renju/_result.txt"
HERE=os.path.dirname(os.path.abspath(__file__));SRC=HERE+"/src";OUT=sys.argv[1]
ns={};exec(open(SRC+"/text.py",encoding="utf-8").read(),ns);CODES,T,R,ENG=ns["CODES"],ns["T"],ns["R"],ns["ENGINES"]
e=html.escape;ALL=[c for c,_ in CODES];IDS=list(ENG);NM={i:f"{ENG[i][0]} {ENG[i][1]}" for i in IDS}   # an engine is always shown with its version
NV=lambda i:f'{ENG[i][0]} <small class="ver">{ENG[i][1]}</small>'
games=json.load(open(HERE+"/data/games.json"));N=len(games);OPS=sorted({g["opening_no"] for g in games});DATE=max(g["date"] for g in games)[:10]
CNT=[sum(i in(g["black"],g["white"]) for g in games) for i in IDS];PER=str(CNT[0]) if len(set(CNT))==1 else f"{min(CNT)}–{max(CNT)}";lab=lambda i:"abcdefghijklmno"[i%15]+str(15-i//15)
slug=lambda g:f'games/{g["no"]:04d}-{g["black"]}-vs-{g["white"]}/'
pts=lambda g,i:.5 if g["winner"]==0 else float((g["black"] if g["winner"]==1 else g["white"])==i)

# ---------- ratings: Bradley-Terry, draw = half a win, plus one virtual draw against an average (2000) opponent ----------
IX={i:k for k,i in enumerate(IDS)};K=len(IDS)
def tally(gs):
    s=[0.]*K;n=[[0]*K for _ in IDS]
    for g in gs:
        a,b=IX[g["black"]],IX[g["white"]];s[a]+=pts(g,g["black"]);s[b]+=pts(g,g["white"]);n[a][b]+=1;n[b][a]+=1
    return s,n
def fit(s,n,it=600,p=None):
    p=list(p or [1.]*K)
    for _ in range(it):
        for a in range(K):p[a]=(s[a]+.5)/(sum(n[a][b]/(p[a]+p[b]) for b in range(K) if n[a][b])+1/(p[a]+1))
    r=[400*math.log10(v) for v in p];m=sum(r)/K;return [2000+v-m for v in r]
S,M=tally(games);elo=fit(S,M);by=[tally([g for g in games if g["opening_no"]==o]) for o in OPS];best=[10**((v-2000)/400) for v in elo];rng=random.Random(20261226);bs=[[] for _ in IDS]
for _ in range(1000):
    c=rng.choices(by,k=len(by));r=fit([sum(x[0][a] for x in c) for a in range(K)],[[sum(x[1][a][b] for x in c) for b in range(K)] for a in range(K)],150,best)
    for a in range(K):bs[a].append(r[a])
rows=[]
for a,i in enumerate(IDS):
    mine=[g for g in games if i in(g["black"],g["white"])];w=sum(pts(g,i)==1 for g in mine);d=sum(g["winner"]==0 for g in mine);b=sorted(bs[a])
    rows.append(dict(id=i,name=NM[i],elo=round(elo[a]),lo=round(b[24]),hi=round(b[974]),games=len(mine),w=w,d=d,l=len(mine)-w-d,score=round((w+d/2)/len(mine),4)))
rows.sort(key=lambda r:-r["elo"]);RANK={r["id"]:k for k,r in enumerate(rows,1)};EL={r["id"]:r["elo"] for r in rows}

# ---------- boards ----------
P=lambda v:36+v*24
GRID='<path d="%s" stroke="#1b1409" fill="none"/>'%"".join(f"M36 {P(i)}H372M{P(i)} 36V372" for i in range(15))+"".join(f'<circle cx="{P(x)}" cy="{P(y)}" r="3" fill="#1b1409"/>' for x,y in((3,3),(11,3),(7,7),(3,11),(11,11)))
COORD='<g font-size="10" fill="#1b1409" text-anchor="middle">'+"".join(f'<text x="{P(i)}" y="402">{"abcdefghijklmno"[i]}</text><text x="11" y="{P(i)+4}">{15-i}</text>' for i in range(15))+"</g>"
def stone(k,m,nums=True):
    x,y=P(m%15),P(m//15);b=k%2
    return f'<g data-n="{k}" data-x="{x}" data-y="{y}"><circle cx="{x}" cy="{y}" r="11" fill="{"#121413" if b else "#fff"}"{"" if b else " stroke=\"#1b1409\""}/>'+(f'<text x="{x}" y="{y+3.6}" font-size="10" font-weight="600" text-anchor="middle" fill="{"#fff" if b else "#121413"}">{k}</text>' if nums else "")+"</g>"
def board(g,nums=True):
    m=g["moves"];x,y=P(m[-1]%15),P(m[-1]//15);lb=f'{NM[g["black"]]} (Black) v {NM[g["white"]]} (White), {len(m)}'
    return f'<svg class="b" viewBox="0 0 408 408" role="img" aria-label="{e(lb)}">{GRID}{COORD if nums else ""}<g class="st">{"".join(stone(k,v,nums) for k,v in enumerate(m,1))}</g><circle class="mk" cx="{x}" cy="{y}" r="11.5" fill="none" stroke="#c3271b" stroke-width="3"/></svg>'
def graph(g):
    """Black's chances as the engines report them; the shaded area is Black's share."""
    n=len(g["moves"]);p=[(g["opening"]+j+1,v) for j,v in enumerate(g["eval"]) if v is not None]
    if len(p)<4:return ""
    X=lambda k:(k-1)/(n-1)*400;pt=[f"{X(k):.0f} {40-v*.38:.0f}" for k,v in p]
    return f'<svg class="eg" viewBox="0 0 400 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0 40H400" stroke="#8a6a2f" vector-effect="non-scaling-stroke"/><path d="M{"L".join(pt)}" fill="none" stroke="#121413" stroke-width="2.5" vector-effect="non-scaling-stroke"/></svg>'
who=lambda g,t:f'<div class="vh"><span><i class="s k"></i>{NM[g["black"]]} <small>{EL[g["black"]]}</small></span><span><i class="s"></i>{NM[g["white"]]} <small>{EL[g["white"]]}</small></span></div>'
def res(g,t):return t["draw"] if g["winner"]==0 else t["won"].format(x=NM[g["black"] if g["winner"]==1 else g["white"]])

# ---------- page shell ----------
def write(p,s):
    p=os.path.join(OUT,p);os.makedirs(os.path.dirname(p),exist_ok=True);open(p,"w",encoding="utf-8").write(s)
pre=lambda l:"" if l=="en" else l+"/"
urls=[]
LICENSE="https://creativecommons.org/licenses/by/4.0/"   # for the game data and ratings, not the site code or the engines
ORG={"@type":"Organization","@id":BASE+"#org","name":NAME,"url":BASE,"logo":BASE+"icon.svg","sameAs":[REPO]}
ORGREF={"@id":BASE+"#org"};DATA={"@id":BASE+"games/#dataset"}
crumbs=lambda lang,*it:{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":k,"name":n,"item":BASE+pre(lang)+u} for k,(n,u) in enumerate([(T[lang]["nav"][0],"")]+list(it),1)]}
def people(a):return [{"@type":"Person","name":x} for x in a.replace(" and contributors","").split(", ")]
def page(lang,path,title,desc,body,multi=True,ld=(),js=("board.js",)):
    t=T[lang];full=pre(lang)+path;L=lambda p,l=lang:"/"+pre(l)+p
    alt="".join(f'<link rel="alternate" hreflang="{c}" href="{BASE}{pre(c)}{path}">' for c in ALL)+f'<link rel="alternate" hreflang="x-default" href="{BASE}{path}">' if multi else ""
    lang_nav="".join(f'<a lang="{c}" hreflang="{c}" href="{L(path if multi else "",c)}"{" aria-current=\"page\"" if c==lang else ""}>{n}</a>' for c,n in CODES)
    write(full+"index.html",f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}{full}">{alt}<meta name="robots" content="max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{BASE}{full}"><meta property="og:image" content="{BASE}og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{NAME}: {e(T[lang]["h1"])}"><meta property="og:locale" content="{t["loc"]}"><meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/json" title="{NAME} data" href="/data/games.json"><link rel="icon" href="/icon.svg" type="image/svg+xml"><link rel="stylesheet" href="/style.css">{"".join(f'<script src="/{j}" defer></script>' for j in js)}
{"".join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False).replace("<","\\u003c")+"</script>" for x in ld)}</head><body>
<header><div class="w"><b><a href="{L("")}">{NAME}</a></b><nav>{"".join(f'<a href="{L(p)}">{n}</a>' for p,n in zip(("","games/","rules/"),t["nav"]))}</nav><nav class="lang" aria-label="Language">{lang_nav}</nav></div></header>
<main>{body(L)}</main>
<footer><div class="w"><p>{t["foot"]}</p><p><a href="{REPO}">GitHub</a> · <time datetime="{DATE}">{DATE}</time></p></div></footer></body></html>''');urls.append((full,path if multi else None))

# ---------- broadcast schedule: every visitor's clock picks the same move ----------
OPEN_S,MOVE_S,END_S=4,2.2,14
cast=[g for g in games if len(g["moves"])<=120 and g["reason"] in("five","overline_win") or g["winner"]==0 and len(g["moves"])<=120 or g["reason"].startswith("forbidden")];random.Random(7).shuffle(cast)
dur=lambda g:round(OPEN_S+MOVE_S*(len(g["moves"])-g["opening"])+END_S,1);CH=[cast[i:i+20] for i in range(0,len(cast),20)]
for k,c in enumerate(CH):write(f"live/{k}.json",json.dumps([dict(n=g["no"],b=g["black"],w=g["white"],o=g["opening"],m=g["moves"],e=g["eval"],r=g["winner"],d=dur(g),u="/"+slug(g)) for g in c],separators=(",",":")))
LIVE=dict(d=[round(sum(map(dur,c)),1) for c in CH],o=OPEN_S,m=MOVE_S,names=NM,elo=EL)
def up(g):  # how surprising the win was
    if g["winner"]==0:return -9999
    a,b=(g["black"],g["white"]) if g["winner"]==1 else (g["white"],g["black"]);return EL[b]-EL[a]
won=[g for g in games if g["reason"] in("five","overline_win")];ln=lambda g:len(g["moves"])
pick=[("up",max(games,key=up)),("sh",min(won,key=ln)),("lo",max(won,key=ln))]+[("dr",g) for g in games if g["winner"]==0][:1]
lead=max((g for g in won if 40<=ln(g)<=70),key=lambda g:(EL[g["black"]]+EL[g["white"]]))
lo,hi=min(r["lo"] for r in rows)-40,max(r["hi"] for r in rows)+40;pos=lambda v:(v-lo)/(hi-lo)*100
cell={(a,b):[g for g in games if {g["black"],g["white"]}=={a,b}] for a in IDS for b in IDS if a!=b}
num=lambda v:f"{v:g}".replace(".5","½").replace("0½","½") if v<1 else f"{v:g}".replace(".5","½")

# ---------- how each opening has turned out for Black ----------
bs_=lambda gs:sum({0:.5,1:1,2:0}[g["winner"]] for g in gs)/len(gs)*100
OB=dict(n=N,b=sum(g["winner"]==1 for g in games),w=sum(g["winner"]==2 for g in games),d=sum(g["winner"]==0 for g in games),p=f"{bs_(games):.0f}")
OT="".join(f'<tr><td>{o}</td><td>{" ".join(map(lab,q[0]["moves"][:q[0]["opening"]]))}</td><td class="n">{bs_(q):.0f}%</td><td class="n">{len(q)}</td></tr>' for o in OPS for q in[[g for g in games if g["opening_no"]==o]])
for lang in ALL:
    t=T[lang];f=dict(n=N,o=len(OPS),g=PER,e=K);fm=lambda s:s.format_map(f)
    top=t["top"].format(d=DATE,**{k+q:v for k,r in zip("abc",rows) for q,v in(("",r["name"]),("r",r["elo"]))})
    ld=[{"@context":"https://schema.org","@type":"WebSite","@id":BASE+"#site","name":NAME,"url":BASE,"inLanguage":ALL,"publisher":ORG},
      {"@context":"https://schema.org","@type":"WebPage","name":fm(t["title"]),"description":top,"url":BASE+pre(lang),"inLanguage":lang,"dateModified":DATE,"isPartOf":{"@id":BASE+"#site"},"about":DATA},
      {"@context":"https://schema.org","@type":"ItemList","name":t["h1"],"description":top,"numberOfItems":K,"itemListOrder":"https://schema.org/ItemListOrderAscending","itemListElement":[{"@type":"ListItem","position":k,"name":r["name"],"url":f'{BASE}{pre(lang)}engines/{r["id"]}/'} for k,r in enumerate(rows,1)]}]
    dataset={"@context":"https://schema.org","@type":"Dataset",**DATA,"name":"Gomoku Rank season 0: renju engine games","description":f"{N:,} renju games between {K} engines ({', '.join(NM.values())}) at one second a move, from {len(OPS)} fixed openings with colours swapped. Includes moves, time per move, engine evaluations, results and ratings.","url":BASE+"games/","version":f"season 0, {DATE}","datePublished":"2026-12-26","dateModified":DATE,"temporalCoverage":f'{min(g["date"] for g in games)[:10]}/{DATE}',"inLanguage":"en","isAccessibleForFree":True,"keywords":["gomoku","renju","omok","wuziqi","five in a row","gomoku engine","engine rating","Elo","game records"],"measurementTechnique":["Round-robin engine games over the Gomocup protocol","Bradley–Terry rating on the Elo scale"],"variableMeasured":["Elo rating","95% rating range","game result","moves","time per move in milliseconds","engine evaluation"],"creator":ORG,**({"license":LICENSE} if LICENSE else {}),"distribution":[{"@type":"DataDownload","name":y.upper(),"encodingFormat":x,"contentUrl":BASE+"data/games."+y} for x,y in(("application/json","json"),("text/csv","csv"),("application/x-go-sgf","sgf"))]}
    def home(L):
        c=t["cols"]
        tr="".join(f'<tr{" class=me" if r["id"]=="komi2" else ""}><td class="rk">{k}</td><td class="nm"><a href="{L("engines/"+r["id"]+"/")}">{NV(r["id"])}</a></td><td class="n big">{r["elo"]}</td><td class="bw"><div class="ci" title="{r["lo"]}–{r["hi"]}"><i style="left:{pos(r["lo"]):.1f}%;width:{pos(r["hi"])-pos(r["lo"]):.1f}%"></i><u style="left:{pos(r["elo"]):.1f}%"></u></div></td><td class="n rg">{r["lo"]}–{r["hi"]}</td><td class="n">{r["score"]*100:.0f}%</td></tr>' for k,r in enumerate(rows,1))
        cards="".join(f'<a class="{"wide" if q==0 else ""}" href="/{slug(g)}">{board(g,False)}<span><b>{t[k]}</b><br>{res(g,t)+"<br>" if g["winner"] else ""}<span class="sm mut">{NM[g["black"]]} – {NM[g["white"]]}, {t["mv"].format(n=ln(g))}</span></span></a>' for q,(k,g) in enumerate(pick))
        def cx(a,b):
            if a==b:return "<td class=x></td>"
            p=sum(pts(g,a) for g in cell[a,b]);q=p/len(cell[a,b]);return f'<td style="--q:{q*100:.0f}%" class="{"hi" if q>.55 else ""}">{num(p)}</td>'
        order=[r["id"] for r in rows];cr="".join(f'<tr><th class="name">{NV(a)}</th>{"".join(cx(a,b) for b in order)}</tr>' for a in order)
        return f'''<div class="hero"><div class="t"><h1>{t["h1"]}</h1><p>{fm(t["lead"])} {top}</p><table class="rank"><thead><tr><th></th><th>{c[0]}</th><th class="n">{c[1]}</th><th class="bw"></th><th class="n">{c[2]}</th><th class="n">{c[3]}</th></tr></thead><tbody>{tr}</tbody></table><p class="sm mut">{fm(t["prov"])} <a href="#rating">{t["rtl"]}</a></p></div>
<div class="stage live" id="live" data-live='{json.dumps(LIVE,separators=(",",":"))}' data-t='{e(json.dumps({k:t[k] for k in("won","draw","move","nxt")},ensure_ascii=False))}'><div class="v"><div class="lh"><h2>{t["bc"]}</h2><span class="mc">{t["move"].format(n=ln(lead))}</span></div>{who(lead,t)}{board(lead)}<div class="ew">{graph(lead)}</div><div class="lf"><b class="rs">{res(lead,t)}</b><a class="op" href="/{slug(lead)}">{t["opn"]}</a></div><p class="sm nx"></p><p class="sm">{t["bcn"]}</p></div></div></div>
<section class="pick"><div class="w"><h2>{t["pick"]}</h2><div class="gl">{cards}</div><p class="btns"><a class="btn" href="{L("games/")}">{fm(t["allg"])}</a><a class="btn o" href="{KOMI}">{t["playk"]}</a></p></div></section>
<section><div class="w"><h2>{t["cross"]}</h2><p>{t["crossp"]}</p><div class="scroll"><table class="cross"><thead><tr><th class="name"></th>{"".join(f"<th>{NV(b)}</th>" for b in order)}</tr></thead><tbody>{cr}</tbody></table></div></div></section>
<section id="rating"><div class="w"><h2>{t["rtl"]}</h2><div class="qa">{"".join(f"<div><h3>{a}</h3><p>{b}</p></div>" for a,b in t["rt"])}</div></div></section>
<section class="dark"><div class="w"><h2>{t["how"]}</h2><dl class="facts">{"".join(f"<div><dt>{fm(a)}</dt><dd>{b}</dd></div>" for a,b in t["facts"])}</dl><p><a href="{L("rules/")}#openings">{t["oh"]}</a></p></div></section>
<section><div class="w two"><h2>{t["coi"]}</h2><p class="lg">{t["coip"]}</p></div></section>
<section><div class="w"><h2>{t["faqh"]}</h2><div class="qa">{"".join(f"<div><h3>{a}</h3><p>{b}</p></div>" for a,b in t["faq"])}</div><p class="btns"><a class="btn" href="{REPO}/issues/new">{t["enter"]}</a></p></div></section>'''
    page(lang,"",fm(t["title"]),fm(t["desc"]),home,True,ld,("live.js",))
    def gtable(gs):
        c=t["gcol"]
        def nm(g,s):
            i=g["black" if s==1 else "white"];return f'<b>{NM[i]}</b>' if g["winner"]==s else NM[i]
        return f'<table class="gt"><thead><tr><th>{c[0]}</th><th>{c[1]}</th><th>{c[2]}</th><th>{c[3]}</th><th class="n">{c[4]}</th></tr></thead><tbody>'+"".join(f'<tr data-e="{g["black"]} {g["white"]}"><td><a href="/{slug(g)}">{g["no"]}</a></td><td>{nm(g,1)}</td><td>{nm(g,2)}</td><td>{"½–½" if g["winner"]==0 else "1–0" if g["winner"]==1 else "0–1"}</td><td class="n">{ln(g)}</td></tr>' for g in gs)+"</tbody></table>"
    def arch(L):return f'<section class="top"><div class="w"><h1>{t["gh"]}</h1><p class="sp">{fm(t["lead"])}</p><div class="bar2"><label>{t["filt"]} <select id="ef"><option value="">{t["all"]}</option>{"".join(f"<option value={i}>{NM[i]}</option>" for i in IDS)}</select></label><span>{t["dl"]}: <a download href="/data/games.sgf">SGF</a> <a download href="/data/games.csv">CSV</a> <a download href="/data/games.json">JSON</a> (<a rel="license" href="{LICENSE}">CC BY 4.0</a>)</span></div>{gtable(games)}</div></section>'
    page(lang,"games/",f'{t["gh"]} | {NAME}',fm(t["gd"]),arch,True,[crumbs(lang,(t["gh"],"games/"))]+([dataset] if lang=="en" else []))
    def rules(L):return f'<section class="top"><div class="w"><h1>{t["rh"]}</h1><p class="sp">{t["rp"]}</p><table class="rules">{"".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a,b in R[lang])}</table></div></section><section id="openings"><div class="w"><h2>{t["oh"]}</h2>{"".join(f"<p>{x}</p>" for x in t["ot"])}<p>{t["os"].format(**OB)}</p><div class="scroll"><table class="ops"><thead><tr><th>{t["oc"][0]}</th><th>{t["oc"][1]}</th><th class="n">{t["oc"][2]}</th><th class="n">{t["oc"][3]}</th></tr></thead><tbody>{OT}</tbody></table></div></div></section>'
    page(lang,"rules/",f'{t["rh"]} | {NAME}',R[lang][0][1]+" "+R[lang][1][1],rules,True,[crumbs(lang,(t["rh"],"rules/"))])
    for r in rows:
        i=r["id"];_,ver,au,li,src,rev,gc=ENG[i];mine=[g for g in games if i in(g["black"],g["white"])]
        es=t["es"].format(x=r["name"],au=au,k=RANK[i],e=K,r=r["elo"],lo=r["lo"],hi=r["hi"],g=r["games"],w=r["w"],dr=r["d"],l=r["l"],p=f"{r['score']*100:.0f}")
        def wdl(gs):w=sum(pts(g,i)==1 for g in gs);d=sum(g["winner"]==0 for g in gs);return f"{w}–{d}–{len(gs)-w-d}"
        def eng(L):
            v=t["ev"];info=[(v[0],ver+(f" ({rev})" if rev not in ver else "")),(v[1],e(au)),(v[2],li),(v[3],f'<a href="{src}">{src.split("//")[1]}</a>' if src else t["np"]),(v[4],f'<a href="{GOMOCUP}">{gc}</a>' if gc else ""),(v[5],wdl([g for g in mine if g["black"]==i])),(v[6],wdl([g for g in mine if g["white"]==i]))]
            vs="".join(f'<tr><td class="nm"><a href="{L("engines/"+o+"/")}">{NM[o]}</a></td><td class="bw2"><div class="sb"><i style="width:{sum(pts(g,i) for g in cell[i,o])/len(cell[i,o])*100:.0f}%"></i></div></td><td class="n">{wdl(cell[i,o])}</td></tr>' for o in [q["id"] for q in rows] if o!=i)
            return f'''<section class="top"><div class="w two"><div><h1>{NV(i)}</h1><p class="huge">{r["elo"]}</p><p>{t["cols"][2]}: {r["lo"]}–{r["hi"]}<br>#{RANK[i]} / {K}</p><p>{e(es)}</p><table class="rules sm2">{"".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a,b in info if b)}</table></div><div><h2>{t["vs"]}</h2><table>{vs}</table></div></div></section><section><div class="w"><h2>{t["eg2"].format(x=r["name"])}</h2>{gtable(mine)}</div></section>'''
        ent={"@type":"SoftwareSourceCode" if src else "CreativeWork","name":ENG[i][0],"version":ver,"author":people(au),**({"codeRepository":src} if src else {}),**({"license":[{"MIT":"https://opensource.org/license/mit","GPL-3.0":"https://www.gnu.org/licenses/gpl-3.0.html","GPL-2.0":"https://www.gnu.org/licenses/old-licenses/gpl-2.0.html"}[x] for x in li.split(", ")]} if li else {})}
        page(lang,f"engines/{i}/",f'{r["name"]}: {r["elo"]} | {t["h1"]}',es,eng,True,[crumbs(lang,(r["name"],f"engines/{i}/")),{"@context":"https://schema.org","@type":"WebPage","name":f'{r["name"]}: {r["elo"]}',"description":es,"url":f"{BASE}{pre(lang)}engines/{i}/","inLanguage":lang,"dateModified":DATE,"isPartOf":{"@id":BASE+"#site"},"mainEntity":ent}])

t=T["en"]
WHY=lambda g:{"five":"five in a row","overline_win":"six or more in a row, which counts for White","move_limit":"reaching 200 moves","full_board":"a full board","timeout":"a timeout","crash":"an engine crash","illegal":"an illegal move"}.get(g["reason"],"a forbidden move by Black ("+g["reason"].replace("forbidden_","").replace("_"," ")+")")
for k,g in enumerate(games):
    n=ln(g);b,w=NM[g["black"]],NM[g["white"]];out=res(g,t)
    def gp(L):
        tm={c:[x for j,x in enumerate(g["ms"]) if (g["opening"]+j)%2==c] for c in(0,1)};a=lambda c:f'{sum(tm[c])/len(tm[c])/1000:.2f} s a move' if tm[c] else ""
        mv="".join(f'<li><i>{i}</i> {lab(m)}</li>' for i,m in enumerate(g["moves"],1));gr=graph(g)
        ctl=f'<div class="vc" hidden><button type="button" aria-label="{t["first"]}">⏮</button><button type="button" aria-label="{t["back"]}">◀</button><button type="button" aria-label="{t["play"]}" data-play="{t["play"]}" data-pause="{t["pause"]}">▶</button><button type="button" aria-label="{t["fwd"]}">▶|</button><input type="range" min="0" max="{n}" value="{n}" aria-label="{t["slider"]}"></div><output class="sm">{n} / {n}</output>'
        nav="".join(f'<a class="btn o" href="/{slug(games[q])}">{s}</a>' for q,s in((k-1,"Previous game"),(k+1,"Next game")) if 0<=q<N)
        return f'''<div class="gp"><div class="stage"><div class="v" data-total="{n}" data-open="{g["opening"]}">{who(g,t)}{board(g)}{ctl}{gr and f'{gr}<p class="sm">{t["eg"]}</p>'}</div></div><div class="t"><h1 class="h">{b} v {w}: {out.lower() if g["winner"]==0 else out} in {n} moves</h1><p class="sp">Game {g["no"]} of season 0 {"was drawn by" if g["winner"]==0 else "ended with"} {WHY(g)}. The first {g["opening"]} moves were a fixed opening. The engines chose every move after that.</p>
<table class="rules sm2"><tr><th>Black</th><td><a href="/engines/{g["black"]}/">{b}</a>, {a(0)}</td></tr><tr><th>White</th><td><a href="/engines/{g["white"]}/">{w}</a>, {a(1)}</td></tr><tr><th>Opening {g["opening_no"]}</th><td>{" ".join(map(lab,g["moves"][:g["opening"]]))}</td></tr><tr><th>Played</th><td>{g["date"][:10]}</td></tr></table><h2 class="h3">Moves</h2><ol class="mv">{mv}</ol><p class="sp"><a download href="/data/sgf/{g["no"]:04d}.sgf">Download SGF</a></p><div class="btns">{nav}</div></div></div>'''
    page("en",slug(g),f'{b} v {w}, game {g["no"]}: {out.lower() if g["winner"]==0 else out} in {n} | {NAME}',f'Replay {b} (Black) against {w} (White) in renju. {out} after {n} moves by {WHY(g)}. Opening {" ".join(map(lab,g["moves"][:g["opening"]]))}.',gp,False,[crumbs("en",(t["gh"],"games/"),(f'Game {g["no"]}',slug(g))),{"@context":"https://schema.org","@type":"CreativeWork","name":f'{b} v {w}, game {g["no"]}',"description":f'{out} in {n} moves by {WHY(g)}.',"url":BASE+slug(g),"dateCreated":g["date"],"inLanguage":"en","isPartOf":DATA,"about":[{"@type":"Thing","name":x,"url":f"{BASE}engines/{q}/"} for x,q in((b,g["black"]),(w,g["white"]))],"encoding":{"@type":"MediaObject","encodingFormat":"application/x-go-sgf","contentUrl":f'{BASE}data/sgf/{g["no"]:04d}.sgf'}}])

# ---------- data, sitemap, assets ----------
def sgf(g):
    p=lambda i:"abcdefghijklmno"[i%15]+"abcdefghijklmno"[i//15]
    return f'(;GM[4]FF[4]SZ[15]RU[Renju]EV[Gomoku Rank season 0]RO[{g["no"]}]DT[{g["date"][:10]}]PB[{NM[g["black"]]}]PW[{NM[g["white"]]}]RE[{["0","B+","W+"][g["winner"]]}]'+"".join(f';{"BW"[i%2]}[{p(m)}]' for i,m in enumerate(g["moves"]))+")\n"
for g in games:write(f'data/sgf/{g["no"]:04d}.sgf',sgf(g))
write("data/games.sgf","".join(map(sgf,games)))
write("data/LICENSE.txt",f"The game records and ratings in this folder are licensed under CC BY 4.0: {LICENSE}\nCredit: {NAME}, {BASE}\n")
write("data/games.json",json.dumps(dict(season=0,license=LICENSE,credit=f"{NAME}, {BASE}",rule="renju 15x15, draw at 200 moves",index="y*15+x, y counted from the top",ms="time for each engine move after the opening",eval="engine's own view, -100 to 100 for Black, null if not reported",engines={i:dict(name=v[0],version=v[1],source=v[4],revision=v[5]) for i,v in ENG.items()},ratings=rows,games=games),separators=(",",":")))
with open(OUT+"/data/games.csv","w",newline="") as fh:
    c=csv.writer(fh);c.writerow("game opening black white winner reason moves date".split())
    for g in games:c.writerow([g["no"],g["opening_no"],g["black"],g["white"],["draw","black","white"][g["winner"]],g["reason"]," ".join(map(lab,g["moves"])),g["date"]])
write("sitemap.xml",'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'+"".join(f'<url><loc>{BASE}{u}</loc><lastmod>{DATE}</lastmod>'+("" if p is None else "".join(f'<xhtml:link rel="alternate" hreflang="{c}" href="{BASE}{pre(c)}{p}"/>' for c in ALL))+"</url>\n" for u,p in urls)+"</urlset>\n")
write("llms.txt",f"""# {NAME}

> A ranking of gomoku and renju engines, with every game published. {T["en"]["top"].format(d=DATE,**{k+q:v for k,r in zip("abc",rows) for q,v in(("",r["name"]),("r",r["elo"]))})}

Season 0: {N:,} renju games between {K} engines on a 15x15 board, one second a move, one CPU core, {len(OPS)} fixed openings with colours swapped. Ratings use the Elo scale (Bradley-Terry fit to all games) and average 2000. Only compare them within this list. The site's operator also wrote komi-omok.

## Ranking on {DATE}

| Rank | Engine | Rating | 95% range | Games | Won | Drawn | Lost |
|---|---|---|---|---|---|---|---|
"""+"".join(f'| {k} | [{r["name"]}]({BASE}engines/{r["id"]}/) | {r["elo"]} | {r["lo"]}-{r["hi"]} | {r["games"]} | {r["w"]} | {r["d"]} | {r["l"]} |\n' for k,r in enumerate(rows,1))+f"""
## Pages

- [Ranking]({BASE}): ratings, head-to-head scores, how ratings are calculated
- [All games]({BASE}games/): every game with a move-by-move replay page
- [Test rules]({BASE}rules/): clock, computer, openings, engine builds, change log

## Data

- [games.json]({BASE}data/games.json): moves, time per move, evaluations, results, ratings
- [games.csv]({BASE}data/games.csv): one game per line
- [games.sgf]({BASE}data/games.sgf): all games in SGF

Licence for the data: [CC BY 4.0]({LICENSE}). Credit "{NAME}" with a link to {BASE}

## Languages

"""+"".join(f"- [{n}]({BASE}{pre(c)})\n" for c,n in CODES))
write("robots.txt",f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n");write(".nojekyll","")
write("icon.svg",'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><path fill="#e2b263" d="M0 0h32v32H0z"/><path stroke="#1b1409" d="M0 16h32M16 0v32"/><circle cx="16" cy="16" r="10" fill="#121413"/></svg>')
write("404.html",f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Page not found | {NAME}</title><body style="font:18px/1.6 system-ui;margin:12vh 8vw"><h1>This page does not exist</h1><p><a href="/">Go to the ranking</a></p></body></html>')
os.makedirs(OUT+"/font",exist_ok=True);shutil.copy(f"{SRC}/FONT-LICENSE.txt",OUT+"/font/OFL.txt")   # not at the top level: GitHub would take it for the licence of the whole site
for x in("style.css","board.js","live.js","sg.woff2","og.png"):
    if os.path.exists(f"{SRC}/{x}"):shutil.copy(f"{SRC}/{x}",OUT)
if "--og" in sys.argv:write("og-source.html",f'<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="/style.css"><style>body{{width:1200px;height:630px;display:grid;grid-template-columns:570px 630px;color-scheme:light;overflow:hidden}}h1{{font-size:64px;margin:0 40px 24px 56px}}p{{font-size:28px;margin:0 40px 0 56px;line-height:1.4}}main{{align-self:center}}div{{background:var(--kaya)}}</style><main><h1>Gomoku engine ranking</h1><p>{K} renju engines<br>Every game to replay</p></main><div>{board(lead)}</div>')
print(N,"games",len(OPS),"openings",len(urls),"pages");[print(r) for r in rows];print("broadcast",len(cast),"games",round(sum(LIVE["d"])/3600,1),"h")
