#!/usr/bin/env python3
"""Builds the whole static site from data/games.json. Usage: build.py OUT_DIR
Change BASE if the site moves to another address."""
import csv,hashlib,html,json,math,os,random,re,shutil,sys
from dashboard import localize, mast, comparison, pairs, archive, COPY
from checks import check
from tracks import TX, switch, classic
import seo
BASE="https://gomokurank.github.io/";REPO="https://github.com/gomokurank/gomokurank.github.io"
KOMI="https://nasser-lim.github.io/komi-omok/";NAME="Gomoku Rank";LOGO='<svg viewBox="0 0 34 34" width="34" height="34" aria-hidden="true"><path fill="#e2b263" d="M0 0h34v34H0z"/><path stroke="#1b1409" d="M0 17h34M17 0v34" /><circle cx="17" cy="17" r="11" fill="#121413"/><circle cx="13" cy="12.500" r="3" fill="#6b706c"/></svg>';GOMOCUP="https://gomocup.org/static/tournaments/2026/results/renju/_result.txt"
HERE=os.path.dirname(os.path.abspath(__file__));SRC=HERE+"/src";OUT=sys.argv[1]
VER=lambda f:f"/{f}?v="+hashlib.sha256(open(f"{SRC}/{f}","rb").read().replace(b"\r\n",b"\n")).hexdigest()[:8]   # a new address when the file changes, so browsers never mix old styles with new pages
ns={};exec(open(SRC+"/text.py",encoding="utf-8").read(),ns);CODES,T,R,ENG=ns["CODES"],ns["T"],ns["R"],ns["ENGINES"]
e=html.escape;ALL=[c for c,_ in CODES];IDS=list(ENG);NM={i:f"{ENG[i][0]} {ENG[i][1]}" for i in IDS}   # an engine is always shown with its version
NV=lambda i:f'{ENG[i][0]} <small class="ver">{ENG[i][1]}</small>'
games=json.load(open(HERE+"/data/games.json"));N=len(games);OPS=sorted({g["opening_no"] for g in games});DATE=max(g["date"] for g in games)[:10]
CNT=[sum(i in(g["black"],g["white"]) for g in games) for i in IDS];PER=str(CNT[0]) if len(set(CNT))==1 else f"{min(CNT)}–{max(CNT)}";lab=lambda i:"abcdefghijklmno"[i%15]+str(15-i//15)
slug=lambda g:f'games/{g["no"]:04d}-{g["black"]}-vs-{g["white"]}/'
pts=lambda g,i:.5 if g["winner"]==0 else float((g["black"] if g["winner"]==1 else g["white"])==i)

ops=json.load(open(HERE+"/arena/openings.json"))
SEAL=json.load(open(HERE+"/../season1/commitment.json"))["sha256"]
check(games,ops,IDS)
prior=json.load(open(HERE+"/data/prior-ratings.json"))
for locale in ALL:
    localize(T[locale],R[locale],locale);x=TX[locale]
    T[locale].update(rkh=x["rkh"],badge=x["badge"],menu=[x["blitz"],x["classic"]]+T[locale]["nav"][1:])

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
# Shared drawing parts. Every page with a board carries them once, right after <body>.
DEFS='<svg class="defs" width="0" height="0" aria-hidden="true"><defs><radialGradient id="gk" cx=".35" cy=".28" r=".8"><stop stop-color="#5d625e"/><stop offset=".45" stop-color="#1d201e"/><stop offset="1" stop-color="#050606"/></radialGradient><radialGradient id="gw" cx=".35" cy=".28" r=".85"><stop stop-color="#fff"/><stop offset=".6" stop-color="#f4f2ea"/><stop offset="1" stop-color="#c9c4b4"/></radialGradient><linearGradient id="wd" x2="1" y2=".25"><stop stop-color="#efc981"/><stop offset=".5" stop-color="#e6b868"/><stop offset="1" stop-color="#dcaa58"/></linearGradient><g id="grid"><rect width="408" height="408" fill="url(#wd)"/><path d="M0 52C120 30 260 84 408 48M0 131C140 160 250 104 408 138M0 214C90 190 300 246 408 208M0 297C150 330 270 270 408 304M0 372C130 350 280 396 408 366" stroke="#c98f3c" stroke-opacity=".32" stroke-width="2" fill="none"/><path d="%s" stroke="#4a3210" stroke-width=".9" fill="none"/><path d="M36 36H372V372H36Z" stroke="#1b1409" stroke-width="1.8" fill="none"/>%s</g></defs></svg>'%("".join(f"M36 {P(i)}H372M{P(i)} 36V372" for i in range(15)),"".join(f'<circle cx="{P(x)}" cy="{P(y)}" r="3" fill="#1b1409"/>' for x,y in((3,3),(11,3),(7,7),(3,11),(11,11))))
GRID='<use href="#grid"/>'
COORD='<g class="co" font-size="10.5" fill="#1b1409" text-anchor="middle">'+"".join(f'<text x="{P(i)}" y="399">{"abcdefghijklmno"[i]}</text><text x="12" y="{P(i)+4}">{15-i}</text>' for i in range(15))+"</g>"
def stone(k,m,nums=True):
    x,y=P(m%15),P(m//15);b=k%2
    return f'<g data-n="{k}" data-x="{x}" data-y="{y}"><circle cx="{x+1.2}" cy="{y+1.8}" r="11" fill="#3b2708" opacity=".38"/><circle cx="{x}" cy="{y}" r="11" fill="url(#{"gk" if b else "gw"})"/>'+(f'<text x="{x}" y="{y+3.7}" font-size="10.5" font-weight="650" text-anchor="middle" fill="{"#fff" if b else "#121413"}">{k}</text>' if nums else "")+"</g>"
def five(g):
    """The two ends of the winning row, or None."""
    if g["reason"] not in("five","overline_win"):return
    m=g["moves"];q=m[-1];mine=set(m[(len(m)-1)%2::2])
    for dx,dy in((1,0),(0,1),(1,1),(1,-1)):
        r=[(q%15,q//15)]
        for s in(1,-1):
            x,y=q%15+s*dx,q//15+s*dy
            while 0<=x<15 and 0<=y<15 and y*15+x in mine:r.append((x,y));x+=s*dx;y+=s*dy
        if len(r)>=5:r.sort();return r[0][1]*15+r[0][0],r[-1][1]*15+r[-1][0]
def winline(g):
    w=five(g);return f'<path class="wl" d="M{P(w[0]%15)} {P(w[0]//15)}L{P(w[1]%15)} {P(w[1]//15)}"/>' if w else ""
def board(g,nums=True):
    m=g["moves"];x,y=P(m[-1]%15),P(m[-1]//15);lb=f'{NM[g["black"]]} (Black) v {NM[g["white"]]} (White), {len(m)}'
    return f'<svg class="b" viewBox="0 0 408 408" role="img" aria-label="{e(lb)}">{GRID}{COORD if nums else ""}{winline(g)}<g class="st">{"".join(stone(k,v,nums) for k,v in enumerate(m,1))}</g><circle class="mk" cx="{x}" cy="{y}" r="11.5"/></svg>'
def played(g,key):return g[key][:len(g["moves"])-g["opening"]]
def est(g):
    """Black's index after each move: the mean of the latest evaluation of each engine that reports one. None before the first."""
    last=[None,None];out=[None]*g["opening"]
    for j,v in enumerate(played(g,"eval")):
        if v is not None:last[(g["opening"]+j)%2]=v
        a=[x for x in last if x is not None];out.append(round(50+sum(a)/len(a)/2) if a else None)
    return out if sum(v is not None for v in played(g,"eval"))>=4 else []
def turning(g):
    """The move from which the winner stayed in front until the end."""
    E=est(g)
    if not E or not g["winner"]:return
    k=len(E);ok=(lambda v:v is not None and v>50) if g["winner"]==1 else (lambda v:v is not None and v<50)
    while k and ok(E[k-1]):k-=1
    return k+1 if k<len(E)-1 and k and E[k-1] is not None else None
def reports(g):return [i for c,i in enumerate((g["black"],g["white"])) if any(v is not None for j,v in enumerate(played(g,"eval")) if (g["opening"]+j)%2==c)]
def verdict(v,t):
    if 45<=v<=55:return t["even"]
    return t["wng" if v>=85 or v<=15 else "ahd"].format(x=t["black"] if v>50 else t["white"])
def area(E):
    n=len(E);p=[(k/n*100,100-max(5,min(95,v))) for k,v in enumerate(E,1) if v is not None]
    return f'M{p[0][0]:.1f} 100L'+"L".join(f"{x:.1f} {y}" for x,y in p)+f"L{p[-1][0]:.1f} 100Z",p[0][0]
def wins(g,t,ctl=""):
    """The estimate panel: who is ahead now (a split bar) and how it changed (Black's share from below, White's from above)."""
    E=est(g)
    if not E:return ctl and f'<div class="nog">{ctl}<p class="sm" data-i="eg0">{t["eg0"]}</p></div>'
    v=E[-1];n=len(E);d,x0=area(E);T_=turning(g);step=10 if n<=70 else 20 if n<=140 else 40
    tick="".join(f'<span style="left:{k/n*100:.1f}%">{k}</span>' for k in range(step,n+1,step))
    q=reports(g);wn=t["black"] if g["winner"]==1 else t["white"]
    return f'''<div class="wp" data-w="{g["winner"]}" data-e="{",".join("" if x is None else str(x) for x in E)}"><div class="index-label"><span data-i="est">{t["est"]}</span></div><div class="wv"><span><i class="s k"></i><span data-i="black">{t["black"]}</span> <b class="pb"></b></span><b class="vd">{t["won"].format(x=wn) if g["winner"] else t["draw"]}</b><span><b class="pw"></b> <span data-i="white">{t["white"]}</span> <i class="s"></i></span></div><div class="wb" hidden><i style="width:50%"></i></div>
<div class="gw"><svg class="eg" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path class="ar" d="{d}"/></svg><i class="op0" style="width:{x0:.1f}%"></i><i class="mid"></i>{f'<i class="tn" style="left:{T_/n*100:.1f}%"></i>' if T_ else ""}<i class="veil"></i><i class="cu"></i><b class="tip" hidden></b>{ctl}</div><div class="tk">{tick}</div>{f'<p class="tnp"><i></i><a href="#{T_}" data-i="turn" data-x="{"black" if g["winner"]==1 else "white"}" data-v="{T_}">{t["turn"].format(x=wn,n=T_)}</a></p>' if T_ else ""}<p class="sm" data-i="{"eg" if len(q)>1 else "eg1"}" data-x="={NM[q[0]]}">{t["eg"] if len(q)>1 else t["eg1"].format(x=NM[q[0]])}</p></div>'''
def who(g,t,extra=("",""),score=False):
    s=("½","½") if g["winner"]==0 else ("1","0") if g["winner"]==1 else ("0","1")
    return '<div class="vh">'+"".join(f'<div class="pl {"k" if c=="k" else "wh"}{" wn" if score and g["winner"]==w else ""}"><i class="s {c}"></i><span class="pn"><b class="n0">{ENG[i][0]}</b> <small>{ENG[i][1]}</small></span><small class="pr">{EL[i]}{x and " · "+x}</small>{f"<b class=sc>{q}</b>" if score else ""}</div>' for c,i,x,q,w in(("k",g["black"],extra[0],s[0],1),("w",g["white"],extra[1],s[1],2)))+"</div>"
def res(g,t):return t["draw"] if g["winner"]==0 else t["won"].format(x=NM[g["black"] if g["winner"]==1 else g["white"]])

# ---------- page shell ----------
def write(p,s):
    p=os.path.join(OUT,p);os.makedirs(os.path.dirname(p),exist_ok=True);open(p,"w",encoding="utf-8").write(s)
pre=lambda l:"" if l=="en" else l+"/"
urls=[]
LICENSE="https://creativecommons.org/licenses/by/4.0/"   # for the game data and ratings, not the site code or the engines
ORG={"@type":"Organization","@id":BASE+"#org","name":NAME,"url":BASE,"logo":BASE+"icon.svg","sameAs":[REPO,seo.YOUTUBE]}
ORGREF={"@id":BASE+"#org"};DATA={"@id":BASE+"games/#dataset"}
crumbs=lambda lang,*it:{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":k,"name":n,"item":BASE+pre(lang)+u} for k,(n,u) in enumerate([(T[lang]["nav"][0],"")]+list(it),1)]}
def people(a):return [{"@type":"Person","name":x} for x in a.replace(" and contributors","").split(", ")]
def page(lang,path,title,desc,body,multi=True,ld=(),js=("board.js",),defs=True):
    t=T[lang];full=pre(lang)+path;L=lambda p,l=lang:"/"+pre(l)+p
    ld=[dict(x,dateModified=seo.UPDATED) if x.get("@type")=="WebPage" else x for x in ld]
    verification=f'<meta name="google-site-verification" content="{seo.GOOGLE_VERIFICATION}">' if full=="" else ""
    alt="".join(f'<link rel="alternate" hreflang="{c}" href="{BASE}{pre(c)}{path}">' for c in ALL)+f'<link rel="alternate" hreflang="x-default" href="{BASE}{path}">' if multi else ""
    lang_nav="".join(f'<a lang="{c}" hreflang="{c}" href="{L(path if multi else "",c)}"{" aria-current=page" if c==lang else ""}>{n}</a>' for c,n in CODES)
    write(full+"index.html",f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}{full}">{alt}<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">{verification}
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{BASE}{full}"><meta property="og:image" content="{BASE}og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{NAME}: {e(T[lang]["h1"])}"><meta property="og:locale" content="{t["loc"]}"><meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{BASE}og.png"><meta name="twitter:image:alt" content="{NAME}: {e(T[lang]['h1'])}">
<link rel="alternate" type="application/json" title="{NAME} data" href="/data/games.json"><link rel="icon" href="/icon.svg" type="image/svg+xml"><link rel="stylesheet" href="{VER("style.css")}">{"".join(f'<script src="{VER(j)}" defer></script>' for j in js)}
{"".join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False).replace("<",chr(92)+"u003c")+"</script>" for x in ld)}</head><body>{DEFS if defs else ""}
<header><div class="w"><b><a href="{L("")}">{LOGO}{NAME}</a></b><nav>{"".join(f'<a href="{L(p)}"{" aria-current=page" if p==path else ""}>{n}</a>' for p,n in zip(("","classic/","games/","rules/"),t["menu"]))}</nav><nav class="lang" aria-label="Language">{lang_nav}</nav></div></header>
<main>{body(L)}</main>
<footer><div class="w"><p>{t["foot"]}</p><p><a href="{L('faq/')}">{t['faqh']}</a> · <a href="{seo.YOUTUBE}">YouTube</a> · <a href="{REPO}">GitHub</a> · <time datetime="{DATE}">{DATE}</time></p></div></footer></body></html>''');urls.append((full,path if multi else None))

# ---------- broadcast schedule: every visitor's clock picks the same move ----------
OPEN_S,MOVE_S,END_S=4,2.2,14
cast=[g for g in games if len(g["moves"])<=120 and g["reason"] in("five","overline_win") or g["winner"]==0 and len(g["moves"])<=120 or g["reason"].startswith("forbidden")];cast=[g for g in cast if est(g)];random.Random(7).shuffle(cast)
dur=lambda g:round(OPEN_S+MOVE_S*(len(g["moves"])-g["opening"])+END_S,1);CH=[cast[i:i+20] for i in range(0,len(cast),20)]
for k,c in enumerate(CH):write(f"live/{k}.json",json.dumps([dict(n=g["no"],b=g["black"],w=g["white"],o=g["opening"],m=g["moves"],e=est(g),l=five(g),r=g["winner"],d=dur(g),u="/"+slug(g)) for g in c],separators=(",",":")))
LIVE=dict(d=[round(sum(map(dur,c)),1) for c in CH],o=OPEN_S,m=MOVE_S,names={i:ENG[i][:2] for i in IDS},elo=EL)
def up(g):  # how surprising the win was
    if g["winner"]==0:return -9999
    a,b=(g["black"],g["white"]) if g["winner"]==1 else (g["white"],g["black"]);return EL[b]-EL[a]
won=[g for g in games if g["reason"] in("five","overline_win")];ln=lambda g:len(g["moves"])
pick=[("up",max(games,key=up)),("sh",min(won,key=ln)),("lo",max(won,key=ln))]+[("dr",g) for g in games if g["winner"]==0][:1]
lead=max((g for g in won if 40<=ln(g)<=70 and len(reports(g))==2),key=lambda g:(EL[g["black"]]+EL[g["white"]]))
lo,hi=min(r["lo"] for r in rows)-40,max(r["hi"] for r in rows)+40;pos=lambda v:(v-lo)/(hi-lo)*100
cell={(a,b):[g for g in games if {g["black"],g["white"]}=={a,b}] for a in IDS for b in IDS if a!=b}
diffs=pairs(IX,elo,bs,cell,pts)
write("data/paired.json",json.dumps(diffs,separators=(",",":")))
num=lambda v:f"{v:g}".replace(".5","½").replace("0½","½") if v<1 else f"{v:g}".replace(".5","½")

# ---------- how each opening has turned out for Black ----------
bs_=lambda gs:sum({0:.5,1:1,2:0}[g["winner"]] for g in gs)/len(gs)*100
OB=dict(n=N,b=sum(g["winner"]==1 for g in games),w=sum(g["winner"]==2 for g in games),d=sum(g["winner"]==0 for g in games),p=f"{bs_(games):.0f}")
def split(w,d,l,t,big=False):
    """Won, drawn, lost as one bar. The numbers stay readable without colour."""
    n=w+d+l;return f'<div class="wdl{" xl" if big else ""}" title="{t["wdl"]}: {w}, {d}, {l}"><div>{"".join(f"<i class={c} style=width:{v/n*100:.1f}%></i>" for c,v in(("w",w),("d",d),("l",l)) if v)}</div><span><b>{w}</b><span>{d}</span><span>{l}</span></span></div>'
AX=[v for v in range(1000,3000,500) if lo<v<hi];GRIDBG=f'background-image:{",".join(["linear-gradient(var(--line),var(--line))"]*len(AX))};background-size:1px 100%;background-repeat:no-repeat;background-position:{",".join(f"{pos(v):.1f}% 0" for v in AX)}'
AXH="".join(f'<span style="left:{pos(v):.1f}%">{v}</span>' for v in AX)
def scale(r):return f'<div class="ci" style="{GRIDBG}" title="{r["lo"]}–{r["hi"]}"><i style="left:{pos(r["lo"]):.1f}%;width:{pos(r["hi"])-pos(r["lo"]):.1f}%"></i><u style="left:{pos(r["elo"]):.1f}%"></u></div>'
def cards_open(t):  # the openings as small boards, each with Black's score
    o=""
    for n in OPS:
        q=[g for g in games if g["opening_no"]==n];m=q[0]["moves"][:q[0]["opening"]];v=bs_(q)
        o+=f'<li><svg class="b" viewBox="0 0 408 408" aria-hidden="true">{GRID}{"".join(stone(k,x) for k,x in enumerate(m,1))}</svg><p><b>{n}</b> <span>{t["black"]} {v:.0f}%</span></p><div class="wb"><i style="width:{v:.0f}%"></i></div><p class="sm mut">{" ".join(map(lab,m))}</p></li>'
    return f'<ol class="opl">{o}</ol>'
for lang in ALL:
    t=T[lang];nf=f"{N:,}".replace(",",{"ru":"\u00a0","vi":"."}.get(lang,","));f=dict(n=nf,o=len(OPS),g=PER,e=K);fm=lambda s:s.format_map(f)
    sc=seo.COPY[lang];t['title'],t['desc']=sc[:2]
    qa=seo.questions(lang,rows,diffs,DATE,N,K,t['faq'])
    top=t["top"].format(d=DATE,**{k+q:v for k,r in zip("abc",rows) for q,v in(("",r["name"]),("r",r["elo"]))})
    ld=[{"@context":"https://schema.org","@type":"WebSite","@id":BASE+"#site","name":NAME,"alternateName":["고모쿠랭크","Gomoku AI Ranking"],"url":BASE,"inLanguage":ALL,"publisher":ORG},
      {"@context":"https://schema.org","@type":"WebPage","name":fm(t["title"]),"description":top,"url":BASE+pre(lang),"inLanguage":lang,"dateModified":DATE,"isPartOf":{"@id":BASE+"#site"},"about":DATA},
      {"@context":"https://schema.org","@type":"ItemList","name":t["h1"],"description":top,"numberOfItems":K,"itemListOrder":"https://schema.org/ItemListOrderAscending","itemListElement":[{"@type":"ListItem","position":k,"name":r["name"],"url":f'{BASE}{pre(lang)}engines/{r["id"]}/'} for k,r in enumerate(rows,1)]}]
    dataset={"@context":"https://schema.org","@type":"Dataset",**DATA,"name":"Gomoku Rank season 0: renju engine games","description":f"{N:,} renju games between {K} engines ({', '.join(NM.values())}) at one second a move, from {len(OPS)} fixed openings with colours swapped. Includes moves, time per move, engine evaluations, results and ratings.","url":BASE+"games/","version":f"season 0, {DATE}","datePublished":"2026-12-26","dateModified":DATE,"temporalCoverage":f'{min(g["date"] for g in games)[:10]}/{DATE}',"inLanguage":"en","isAccessibleForFree":True,"keywords":["gomoku","renju","omok","wuziqi","five in a row","gomoku engine","engine rating","Elo","game records"],"measurementTechnique":["Round-robin engine games over the Gomocup protocol","Bradley–Terry rating on the Elo scale"],"variableMeasured":["Elo rating","95% rating range","game result","moves","time per move in milliseconds","engine evaluation"],"creator":ORG,**({"license":LICENSE} if LICENSE else {}),"distribution":[{"@type":"DataDownload","name":y.upper(),"encodingFormat":x,"contentUrl":BASE+"data/games."+y} for x,y in(("application/json","json"),("text/csv","csv"),("application/x-go-sgf","sgf"))]}
    def home(L):
        c=t["cols"]
        tr="".join(f'<tr><td class="rk"><i class="rs{" t" if k<4 else ""}">{k}</i></td><td class="nm"><a href="{L("engines/"+r["id"]+"/")}">{NV(r["id"])}</a></td><td class="n big">{r["elo"]}<small class="rg">{r["lo"]}–{r["hi"]}</small></td><td class="bw">{scale(r)}</td><td class="wd">{split(r["w"],r["d"],r["l"],t)}</td><td class="n sc">{r["score"]*100:.1f}%</td></tr>' for k,r in enumerate(rows,1))
        cards="".join(f'<a class="{"wide" if q==0 else ""}" href="/{slug(g)}">{board(g,False)}<span><b>{t[k]}</b><br>{res(g,t)+"<br>" if g["winner"] else ""}<span class="sm mut">{NM[g["black"]]} – {NM[g["white"]]}, {t["mv"].format(n=ln(g))}</span></span></a>' for q,(k,g) in enumerate(pick))
        def cx(a,b):
            if a==b:return "<td class=x></td>"
            p=sum(pts(g,a) for g in cell[a,b]);q=p/len(cell[a,b]);return f'<td style="--q:{q*100:.0f}%;--fg:{"white" if q>=.71 else "#061524"}"><a href="{L("games/")}#{a}+{b}" title="{NM[a]} – {NM[b]}: {num(p)} / {len(cell[a,b])}">{num(p)}</a></td>'
        order=[r["id"] for r in rows];cr="".join(f'<tr><th class="name">{NV(a)}</th>{"".join(cx(a,b) for b in order)}</tr>' for a in order)
        return f'''{mast(lang,t,nf,K,len(OPS),DATE,L)}
{switch(lang,L,"blitz")}
<div class="desk w"><div id="ranking"><div class="stand"><h2>{t["rkh"]}</h2><a href="{L("games/")}">{fm(t["allg"])} ↗</a></div>
<table class="rank"><thead><tr><th>#</th><th>{c[0]}</th><th class="n">{c[1]}</th><th class="bw">{c[2]}<div class="ax" aria-label="{c[2]}">{AXH}</div></th><th class="wd">{t["wdl"]}</th><th class="n sc">{c[3]}</th></tr></thead><tbody>{tr}</tbody></table>
<p class="sm mut">{fm(t["prov"])} <a href="#rating">{t["rtl"]}</a></p>
{comparison(lang,t,L,NM,diffs,order)}</div>
<aside><div class="stage live" id="live" data-live='{json.dumps(LIVE,separators=(",",":"))}' data-t='{e(json.dumps({k:t[k] for k in("won","draw","move","nxt","black","white","even","ahd","wng","fo","na","eg")},ensure_ascii=False))}'><div class="v"><div class="lh"><h2>{t["bc"]}</h2><span class="mc">{t["move"].format(n=ln(lead))}</span></div>{who(lead,t)}{board(lead)}{wins(lead,t)}<div class="lf"><b class="rs">{res(lead,t)}</b><a class="op" href="/{slug(lead)}">{t["opn"]}</a></div><p class="sm nx"></p><p class="sm">{t["bcn"]}</p></div></div><a class="audit-link" href="{L('rules/')}#audit">{COPY[lang][11]} ↗</a></aside></div>
<section class="pick"><div class="w"><h2>{t["pick"]}</h2><div class="gl">{cards}</div><p class="btns"><a class="btn o" href="{KOMI}">{t["playk"]}</a></p></div></section>
<section><div class="w"><h2>{t["cross"]}</h2><p>{t["crossp"]}</p><div class="scroll"><table class="cross"><thead><tr><th class="name"></th>{"".join(f"<th>{NV(b)}</th>" for b in order)}</tr></thead><tbody>{cr}</tbody></table></div></div></section>
<section id="rating"><div class="w"><h2>{t["rtl"]}</h2><div class="qa">{"".join(f"<div><h3>{a}</h3><p>{b}</p></div>" for a,b in t["rt"])}</div></div></section>
<section class="kaya"><div class="w"><h2>{t["how"]}</h2><dl class="facts">{"".join(f"<div><dt>{fm(a)}</dt><dd>{b}</dd></div>" for a,b in t["facts"])}</dl><p><a href="{L("rules/")}#openings">{t["oh"]}</a></p></div></section>
<section id="coi"><div class="w two"><h2>{t["coi"]}</h2><p class="lg">{t["coip"]}</p></div></section>
<section id="questions"><div class="w"><h2>{sc[2]}</h2>{seo.render(qa[:3])}<p class="btns"><a class="btn" href="{L('faq/')}">{sc[4]} ↗</a><a class="btn o" href="{REPO}/issues/new">{t["enter"]}</a></p></div></section>'''
    page(lang,"",fm(t["title"]),fm(t["desc"]),home,True,ld,("board.js","live.js","compare.js"))
    def faq(L):
        return f'<section class="top"><div class="w"><p class="mut">{NAME} · {TX[lang]["badge"]}</p><h1>{sc[2]}</h1><p>{fm(t["desc"])}</p>{seo.render(qa)}<h2>{sc[5]}</h2><p class="btns"><a class="btn" href="{L("rules/")}">{t["nav"][-1]}</a><a class="btn o" href="{L("games/")}">{t["nav"][1]}</a><a class="btn o" href="{L("classic/")}">{TX[lang]["classic"]}</a><a class="btn o" href="{REPO}">GitHub</a></p><p class="sm"><a href="/data/search-answers.json">JSON · 6 languages</a> · <time datetime="{seo.UPDATED}">{seo.UPDATED}</time></p></div></section>'
    page(lang,"faq/",sc[3],fm(t['desc']),faq,True,[crumbs(lang,(t['faqh'],'faq/')),seo.schema(BASE,lang,qa)],js=(),defs=False)
    def gtable(gs):
        c=t["gcol"]
        def nm(g,s):
            i=g["black" if s==1 else "white"];return f'<i class="s {"k" if s==1 else "w"}"></i>'+(f'<b>{NM[i]}</b>' if g["winner"]==s else NM[i])
        return f'<table class="gt"><thead><tr><th>{c[0]}</th><th>{c[1]}</th><th>{c[2]}</th><th>{c[3]}</th><th class="n">{c[4]}</th></tr></thead><tbody>'+"".join(f'<tr data-e="{g["black"]} {g["white"]}"><td><a href="/{slug(g)}">{g["no"]}</a></td><td>{nm(g,1)}</td><td>{nm(g,2)}</td><td>{"½–½" if g["winner"]==0 else "1–0" if g["winner"]==1 else "0–1"}</td><td class="n">{ln(g)}</td></tr>' for g in gs)+"</tbody></table>"
    def arch(L):return f'<section class="top"><div class="w"><h1>{t["gh"]}</h1><p class="sp"><b class="tag">{t["badge"]}</b></p><p>{fm(t["lead"])}</p><div class="bar2"><label>{t["filt"]} <select id="ef"><option value="">{t["all"]}</option>{"".join(f"<option value={i}>{NM[i]}</option>" for i in IDS)}</select></label><label>{t["opp"]} <select id="eo"><option value="">{t["all"]}</option>{"".join(f"<option value={i}>{NM[i]}</option>" for i in IDS)}</select></label><output id="ec" data-t="{t["cnt"]}">{t["cnt"].format(n=nf)}</output><span>{t["dl"]}: <a download href="/data/games.sgf">SGF</a> <a download href="/data/games.csv">CSV</a> <a download href="/data/games.json">JSON</a> (<a rel="license" href="{LICENSE}">CC BY 4.0</a>)</span></div>{gtable(games)}</div></section>'
    page(lang,"games/",f'{t["gh"]} | {NAME}',fm(t["gd"]),arch,True,[crumbs(lang,(t["gh"],"games/"))]+([dataset] if lang=="en" else []))
    page(lang,"classic/",f'{TX[lang]["page"]} | {NAME}',TX[lang]["desc"],lambda L:classic(lang,L,REPO,SEAL),True,[crumbs(lang,(TX[lang]["classic"],"classic/")),{"@context":"https://schema.org","@type":"WebPage","name":TX[lang]["page"],"description":TX[lang]["desc"],"url":f"{BASE}{pre(lang)}classic/","inLanguage":lang,"isPartOf":{"@id":BASE+"#site"}}])
    season_label,notice= {
        'en':('Season 1 rules & fairness charter','Season 0 results remain unchanged. Season 1 has 100 sealed openings. Play has not started.'),
        'ko':('시즌 1 평가 규정과 공정성 헌장','시즌 0 결과는 그대로 유지됩니다. 시즌 1 개막 100개를 봉인했고 아직 대국을 시작하지 않았습니다.'),
        'zh':('第 1 赛季规则与公平章程','第 0 赛季成绩不变。第 1 赛季已封存 100 个开局，尚未开赛。'),
        'ja':('シーズン1の規定と公正憲章','シーズン0の結果は変わりません。シーズン1の開始局面100件を封印し、対局はまだ始まっていません。'),
        'vi':('Quy tắc và cam kết công bằng mùa 1','Kết quả mùa 0 không đổi. Đã niêm phong 100 khai cuộc mùa 1. Chưa thi đấu.'),
        'ru':('Регламент и хартия честной игры сезона 1','Итоги сезона 0 без изменений. Зафиксированы 100 дебютов сезона 1. Игры ещё не начались.')
    }[lang]
    def rules(L):return f'<section class="top"><div class="w"><h1>{t["rh"]}</h1><p class="sp"><b class="tag">{t["badge"]}</b></p><p>{notice} <a href="{L("classic/")}">{TX[lang]["classic"]}</a></p><p><a href="{REPO}/tree/main/season1">{season_label} ↗</a> · <a href="/season1/commitment.json">SHA-256</a></p><table class="rules">{"".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a,b in R[lang][:-2]+R[lang][-1:])}</table><div id="audit"><h2>{COPY[lang][11]}</h2><a href="/data/paired.json">Δ Elo · JSON</a> · <a href="/data/audit.json">SHA-256 · JSON</a>{archive(lang,t,prior)}</div></div></section><section id="openings"><div class="w"><h2>{t["oh"]}</h2>{"".join(f"<p>{x}</p>" for x in t["ot"])}<p>{t["os"].format(**{**OB,"n":nf})}</p>{cards_open(t)}</div></section>'
    page(lang,"rules/",f'{t["rh"]} | {NAME}',R[lang][0][1]+" "+R[lang][1][1],rules,True,[crumbs(lang,(t["rh"],"rules/"))])
    for r in rows:
        i=r["id"];_,ver,au,li,src,rev,gc=ENG[i];mine=[g for g in games if i in(g["black"],g["white"])]
        es=t["es"].format(x=r["name"],au=au,k=RANK[i],e=K,r=r["elo"],lo=r["lo"],hi=r["hi"],g=r["games"],w=r["w"],dr=r["d"],l=r["l"],p=f"{r['score']*100:.0f}")
        def wdl(gs):w=sum(pts(g,i)==1 for g in gs);d=sum(g["winner"]==0 for g in gs);return f"{w}–{d}–{len(gs)-w-d}"
        def eng(L):
            v=t["ev"];info=[(v[0],ver+(f" ({rev})" if rev not in ver else "")),(v[1],e(au)),(v[2],li),(v[3],f'<a href="{src}">{src.split("//")[1]}</a>' if src else t["np"]),(v[4],f'<a href="{GOMOCUP}">{gc}</a><br><small class="mut">{ns["GN"][lang][ns["GOMOCUP_ENTRY"][i]==ver].format(v=ns["GOMOCUP_ENTRY"][i],x=ver)}</small>' if gc else ""),(v[5],wdl([g for g in mine if g["black"]==i])),(v[6],wdl([g for g in mine if g["white"]==i]))]
            W=lambda gs:(sum(pts(g,i)==1 for g in gs),sum(g["winner"]==0 for g in gs),sum(pts(g,i)==0 for g in gs))
            info=[x for x in info if x[0] not in(v[5],v[6])]
            vs="".join(f'<tr><td class="rk"><i class="rs{" t" if RANK[o]<4 else ""}">{RANK[o]}</i></td><td class="nm"><a href="{L("engines/"+o+"/")}">{NV(o)}</a></td><td class="wd">{split(*W(cell[i,o]),t)}</td><td class="n"><a href="{L("games/")}#{i}+{o}">{sum(pts(g,i) for g in cell[i,o])/len(cell[i,o])*100:.0f}%</a></td></tr>' for o in [q["id"] for q in rows] if o!=i)
            sides="".join(f'<div><h3><i class="s {c}"></i>{h}</h3>{split(*W([g for g in mine if g[k]==i]),t,True)}</div>' for c,k,h in(("k","black",v[5]),("w","white",v[6])))
            return f'''<div class="ehero"><div class="w"><div><h1>{NV(i)}</h1><p>{e(es)}</p></div><div class="lists"><div class="erk"><h2>{TX[lang]["blitz"]}</h2><span class="ps">{RANK[i]}</span><p class="huge">{r["elo"]}</p><p>{t["cols"][2]}: {r["lo"]}–{r["hi"]}</p></div><div class="ecl"><h2><a href="{L("classic/")}">{TX[lang]["classic"]}</a></h2><p><b>{TX[lang]["esoon"]}</b><br>{TX[lang]["eday"]}</p></div></div><div class="escale"><div class="ax">{AXH}</div><div class="all">{"".join(f'<a style="left:{pos(q["elo"]):.1f}%" href="{L("engines/"+q["id"]+"/")}" title="{q["name"]}: {q["elo"]}" aria-label="{q["name"]}: {q["elo"]}"{" class=me" if q["id"]==i else ""}></a>' for q in rows)}</div></div></div></div>
<section class="top"><div class="w two ed"><div><h2>{t["wdl"]}</h2>{split(r["w"],r["d"],r["l"],t,True)}<div class="sides">{sides}</div><table class="rules sm2">{"".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a,b in info if b)}</table></div><div><h2>{t["vs"]}</h2><table class="vst">{vs}</table></div></div></section><section><div class="w"><h2>{t["eg2"].format(x=r["name"])}</h2><div class="bar2"><label>{t["opp"]} <select id="eo"><option value="">{t["all"]}</option>{"".join(f"<option value={q}>{NM[q]}</option>" for q in IDS if q!=i)}</select></label><output id="ec" data-t="{t["cnt"]}">{t["cnt"].format(n=len(mine))}</output></div>{gtable(mine)}</div></section>'''
        ent={"@type":"SoftwareSourceCode" if src else "CreativeWork","name":ENG[i][0],"version":ver,"author":people(au),**({"codeRepository":src} if src else {}),**({"license":[{"MIT":"https://opensource.org/license/mit","GPL-3.0":"https://www.gnu.org/licenses/gpl-3.0.html","GPL-2.0":"https://www.gnu.org/licenses/old-licenses/gpl-2.0.html"}[x] for x in li.split(", ")]} if li else {})}
        page(lang,f"engines/{i}/",f'{r["name"]}: {r["elo"]} | {t["h1"]}',es,eng,True,[crumbs(lang,(r["name"],f"engines/{i}/")),{"@context":"https://schema.org","@type":"WebPage","name":f'{r["name"]}: {r["elo"]}',"description":es,"url":f"{BASE}{pre(lang)}engines/{i}/","inLanguage":lang,"dateModified":DATE,"isPartOf":{"@id":BASE+"#site"},"mainEntity":ent}])

t=T["en"]
WHY=lambda g:{"five":"five in a row","overline_win":"six or more in a row, which counts for White","move_limit":"reaching 200 moves","full_board":"a full board","timeout":"a timeout","crash":"an engine crash","illegal":"an illegal move"}.get(g["reason"],"a forbidden move by Black ("+g["reason"].replace("forbidden_","").replace("_"," ")+")")
for k,g in enumerate(games):
    n=ln(g);b,w=NM[g["black"]],NM[g["white"]];out=res(g,t)
    def gp(L):
        tm={c:[x for j,x in enumerate(played(g,"ms")) if (g["opening"]+j)%2==c] for c in(0,1)};a=lambda c:f'{sum(tm[c])/len(tm[c])/1000:.2f}' if tm[c] else ""
        I=lambda k,v=None,x=None,tag="span":f'<{tag} data-i="{k}"{"" if v is None else f" data-v={chr(34)}{v}{chr(34)}"}{"" if x is None else f" data-x={chr(34)}={x}{chr(34)}"}>{t[k].format(n=v,x=x)}</{tag}>'
        mv="".join(f'<li><a class="{"k" if i%2 else "w"}" href="#{i}"><i>{i}</i>{lab(m)}</a></li>' for i,m in enumerate(g["moves"],1))
        B=lambda c,k,d,x="":f'<button type="button" class="{c}" data-a="{k}" aria-label="{t[k]}" title="{t[k]}"{x}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg></button>'
        rg=f'<input type="range" min="0" max="{n}" value="{n}" aria-label="{t["slider"]}" data-a="slider">'
        vc=f'<div class="vc" hidden>{B("b1","first","M5 5h3v14H5zM20 5v14L9 12z")}{B("b2","back","M17 5v14L6 12z")}{B("bp","play","M7 4v16l13-8z")}{B("b3","fwd","M7 5v14l11-7z")}<output>{n} / {n}</output><button type="button" class="tx bs" data-a="spd" aria-label="{t["spd"]}" title="{t["spd"]}">1×</button><button type="button" class="tx bn" aria-pressed="true">{I("nums")}</button></div>'
        r_=g["reason"] if g["reason"] in t else "forbidden";pair=len(cell[g["black"],g["white"]])
        nav="".join(f'<a class="btn o" href="/{slug(games[q])}">{I(s)}</a>' for q,s in((k-1,"prev"),(k+1,"next")) if 0<=q<N)
        ex=[f'<span data-i="spm" data-v="{a(c)}">{t["spm"].format(n=a(c))}</span>' if a(c) else "" for c in(0,1)]
        wp=wins(g,t,rg);wi=NM[g["black"] if g["winner"]==1 else g["white"]]
        return f'''<div class="gp"><div class="stage"><div class="v" data-total="{n}" data-open="{g["opening"]}">{who(g,t,ex,True)}{board(g)}{vc}{wp}<p class="sm kb" hidden data-i="kb">{t["kb"]}</p></div></div><div class="t"><p class="mut">{I("badge")} · {I("gm",g["no"])}</p><h1 class="h">{b} v {w}</h1><p class="res">{I("draw") if g["winner"]==0 else I("won",None,wi)}, {I("mv",n)}</p><p>{I("sum",g["opening"])}</p>
<table class="rules sm2"><tr><th data-i="black">Black</th><td><a data-l href="/engines/{g["black"]}/">{b}</a></td></tr><tr><th data-i="white">White</th><td><a data-l href="/engines/{g["white"]}/">{w}</a></td></tr><tr><th data-i="endd">{t["endd"]}</th><td>{I(r_)}{" ("+g["reason"].replace("forbidden_","").replace("_"," ")+")" if r_=="forbidden" else ""}</td></tr><tr><th>{I("opg",g["opening_no"])}</th><td><a data-l href="/rules/#openings">{" ".join(map(lab,g["moves"][:g["opening"]]))}</a></td></tr><tr><th data-i="played">{t["played"]}</th><td>{g["date"][:10]}</td></tr></table><h2 class="h3" data-i="mvs">{t["mvs"]}</h2><ol class="mv">{mv}</ol><p class="sp"><a data-l href="/games/#{g["black"]}+{g["white"]}">{I("pair",pair)}</a><br><a download href="/data/sgf/{g["no"]:04d}.sgf">{I("sgf")}</a></p><div class="btns">{nav}</div></div></div>'''
    page("en",slug(g),f'{b} v {w}, game {g["no"]}: {out.lower() if g["winner"]==0 else out} in {n} | {NAME}',f'Replay {b} (Black) against {w} (White) in renju. {out} after {n} moves by {WHY(g)}. Opening {" ".join(map(lab,g["moves"][:g["opening"]]))}.',gp,False,[crumbs("en",(t["gh"],"games/"),(f'Game {g["no"]}',slug(g))),{"@context":"https://schema.org","@type":"CreativeWork","name":f'{b} v {w}, game {g["no"]}',"description":f'{out} in {n} moves by {WHY(g)}.',"url":BASE+slug(g),"dateCreated":g["date"],"inLanguage":"en","isPartOf":DATA,"about":[{"@type":"Thing","name":x,"url":f"{BASE}engines/{q}/"} for x,q in((b,g["black"]),(w,g["white"]))],"encoding":{"@type":"MediaObject","encodingFormat":"application/x-go-sgf","contentUrl":f'{BASE}data/sgf/{g["no"]:04d}.sgf'}}])

# ---------- data, sitemap, assets ----------
def sgf(g):
    p=lambda i:"abcdefghijklmno"[i%15]+"abcdefghijklmno"[i//15]
    return f'(;GM[4]FF[4]SZ[15]RU[Renju]EV[Gomoku Rank season 0]RO[{g["no"]}]DT[{g["date"][:10]}]PB[{NM[g["black"]]}]PW[{NM[g["white"]]}]RE[{["0","B+","W+"][g["winner"]]}]'+"".join(f';{"BW"[i%2]}[{p(m)}]' for i,m in enumerate(g["moves"]))+")\n"
for g in games:write(f'data/sgf/{g["no"]:04d}.sgf',sgf(g))
write("data/games.sgf","".join(map(sgf,games)))
write("data/LICENSE.txt",f"The game records and ratings in this folder are licensed under CC BY 4.0: {LICENSE}\nCredit: {NAME}, {BASE}\n")
write("data/games.json",json.dumps(dict(season=0,license=LICENSE,credit=f"{NAME}, {BASE}",rule="renju 15x15, draw at 200 moves",index="y*15+x, y counted from the top",ms="milliseconds per attempt after the opening, including a final failed attempt for illegal/timeout/crash",eval="engine's own view, -100 to 100 for Black, null if not reported, aligned to ms",engines={i:dict(name=v[0],version=v[1],source=v[4],revision=v[5]) for i,v in ENG.items()},ratings=rows,games=games),separators=(",",":")))
with open(OUT+"/data/games.csv","w",newline="") as fh:
    c=csv.writer(fh);c.writerow("game opening black white winner reason moves date".split())
    for g in games:c.writerow([g["no"],g["opening_no"],g["black"],g["white"],["draw","black","white"][g["winner"]],g["reason"]," ".join(map(lab,g["moves"])),g["date"]])
write("sitemap.xml",'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'+"".join(f'<url><loc>{BASE}{u}</loc><lastmod>{seo.UPDATED}</lastmod>'+("" if p is None else "".join(f'<xhtml:link rel="alternate" hreflang="{c}" href="{BASE}{pre(c)}{p}"/>' for c in ALL)+f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}{p}"/>')+"</url>\n" for u,p in urls)+"</urlset>\n")
answer_data={l:seo.questions(l,rows,diffs,DATE,N,K,T[l]['faq']) for l in ALL}
write('data/search-answers.json',json.dumps(dict(name=NAME,url=BASE,updated=seo.UPDATED,season_data_date=DATE,answers={l:[dict(question=q,answer=a,url=f'{BASE}{pre(l)}faq/#answer-{i}') for i,(q,a) in enumerate(v,1)] for l,v in answer_data.items()}),ensure_ascii=False,indent=2)+'\n')
write("llms.txt",f"""# {NAME}

> A ranking of gomoku and renju engines, with every game published. {T["en"]["top"].format(d=DATE,**{k+q:v for k,r in zip("abc",rows) for q,v in(("",r["name"]),("r",r["elo"]))})}

The site has two separate lists. Blitz (this table, Season 0) is finished. Classic (Season 1: 180 seconds a game, up to 30 seconds a move, 1 GiB of memory) is in preparation and has no games yet. Never mix their ratings.

Season 0: {N:,} renju games between {K} engines on a 15x15 board, one second a move, one CPU core, {len(OPS)} fixed openings with colours swapped. Ratings use the Elo scale (Bradley-Terry fit to all games) and average 2000. Only compare them within this list. The site's operator also wrote komi-omok.

## Blitz ranking on {DATE}

| Rank | Engine | Rating | 95% range | Games | Won | Drawn | Lost |
|---|---|---|---|---|---|---|---|
"""+"".join(f'| {k} | [{r["name"]}]({BASE}engines/{r["id"]}/) | {r["elo"]} | {r["lo"]}-{r["hi"]} | {r["games"]} | {r["w"]} | {r["d"]} | {r["l"]} |\n' for k,r in enumerate(rows,1))+f"""
## Pages

- [Blitz ranking]({BASE}): ratings, head-to-head scores, how ratings are calculated
- [Classic]({BASE}classic/): status, steps before play and differences from Blitz
- [All games]({BASE}games/): every game with a move-by-move replay page
- [Test rules]({BASE}rules/): clock, computer, openings, engine builds, change log
- [Questions and answers]({BASE}faq/): benchmark scope, strongest-engine question, Elo, replay and limitations
- [Machine-readable answers]({BASE}data/search-answers.json): the same visible answers in six languages, with source-page anchors
- [Official video channel]({seo.YOUTUBE}): AI engine match videos

## Data

- [games.json]({BASE}data/games.json): moves, time per move, evaluations, results, ratings
- [games.csv]({BASE}data/games.csv): one game per line
- [games.sgf]({BASE}data/games.sgf): all games in SGF

Licence for the data: [CC BY 4.0]({LICENSE}). Credit "{NAME}" with a link to {BASE}

## Languages

"""+"".join(f"- [{n}]({BASE}{pre(c)})\n" for c,n in CODES)+'\n## Questions and answers\n\n'+ '\n\n'.join(f'### {q}\n\n{a}' for q,a in answer_data['en']))
write("robots.txt",f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n");write(".nojekyll","")
write("icon.svg",'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><path fill="#e2b263" d="M0 0h32v32H0z"/><path stroke="#1b1409" d="M0 16h32M16 0v32"/><circle cx="16" cy="16" r="10" fill="#121413"/></svg>')
write("data/audit.json",json.dumps(dict(season=0,games=N,openings=len(ops),attempts=sum(len(g["ms"]) for g in games),
    reasons={x:sum(g["reason"]==x for g in games) for x in sorted({g["reason"] for g in games})},
    historical_limits="No original binary or referee hashes, memory measurements or illegal move coordinates",
    sha256={k:hashlib.sha256(open(HERE+"/"+k,"rb").read().replace(b"\r\n",b"\n")).hexdigest() for k in ("arena/openings.json","data/games.json","data/prior-ratings.json","checks.py")},
    hashing="source/ paths, LF line endings",paired="A minus B, low, high, wins, draws, losses. Opening bootstrap n=1000, seed=20261226, indices 24/974 for higher rating minus lower, reverse by sign"),indent=2))
write("404.html",f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex"><title>Page not found | {NAME}</title><body style="font:18px/1.6 system-ui;margin:12vh 8vw"><h1>This page does not exist</h1><p><a href="/">Go to the ranking</a></p></body></html>')
os.makedirs(OUT+"/font",exist_ok=True);shutil.copy(f"{SRC}/FONT-LICENSE.txt",OUT+"/font/OFL.txt")   # not at the top level: GitHub would take it for the licence of the whole site
write("ui.json",json.dumps({l:{k:T[l][k] for k in ns["UI_KEYS"]} for l in ALL if l!="en"},ensure_ascii=False,separators=(",",":")))
for x in("style.css","board.js","live.js","compare.js","sg.woff2","og.png"):
    if os.path.exists(f"{SRC}/{x}"):shutil.copy(f"{SRC}/{x}",OUT)
og_list="".join(f"<li><a><i class='rs{' t' if k<4 else ''}'>{k}</i><span>{NV(r['id'])}</span><strong>{r['elo']}</strong></a></li>" for k,r in enumerate(rows[:5],1))
if "--og" in sys.argv:write("og-source.html",f'<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="/style.css"><style>body{{width:1200px;height:630px;display:grid;grid-template-columns:570px 630px;color-scheme:light;overflow:hidden}}h1{{font-size:60px;margin:0 40px 34px 50px}}main{{align-self:center}}.l5{{margin:0 40px 0 50px}}.l5 a{{font-size:26px;padding:13px 0}}.l5 strong{{font-size:32px}}.l5 .ver{{font-size:18px}}.og{{background:var(--kaya)}}</style>{DEFS}<main><h1>Gomoku engine ranking</h1><ol class="l5">{og_list}</ol></main><div class="og">{board(lead)}</div>')
print(N,"games",len(OPS),"openings",len(urls),"pages");[print(r) for r in rows];print("broadcast",len(cast),"games",round(sum(LIVE["d"])/3600,1),"h")
import shutil
for file in ('commitment.json','rules.md','charter.md','README.md'):
    os.makedirs(OUT+'/season1',exist_ok=True)
    if os.path.abspath(OUT+'/season1/'+file)!=os.path.abspath(HERE+'/../season1/'+file):
        shutil.copy(HERE+'/../season1/'+file,OUT+'/season1/'+file)
