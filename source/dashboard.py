"""Public season notes and paired opening comparisons."""
from html import escape
import json

COPY={
'en':('Engines','Games','Openings','Per move','Rating gap','No clear lead','Gap excludes zero','Engine evaluation','Relative index, not a win probability. Latest reports are carried forward.','Too few evaluations to plot.','350 MiB requested per engine. No OS cap or measured peak was recorded.','Audit trail','Before withdrawal','Historical snapshot only. The original referee build, binary hashes and invalid coordinates are unavailable.','The interval uses paired differences across 1,000 resamples of the same openings.','Recorded game · device clock'),
'ko':('참가 엔진','전체 대국','시작 수순','착수 시간','평점 차이','우열 미확정','차이 구간에 0 미포함','엔진 형세 지수','승률과 다른 상대 지수입니다. 새 평가가 없으면 직전 값을 유지합니다.','형세 평가가 부족해 그래프를 생략했습니다.','엔진마다 350 MiB를 요청했습니다. 운영체제 제한이나 최대 사용량 기록은 없습니다.','검증 기록','철회 전 순위','당시의 중간 집계입니다. 원본 심판 버전, 실행 파일 해시, 불법 착수 좌표는 남아 있지 않습니다.','같은 시작 수순을 1,000회 재표집해 매회 두 엔진의 점수 차이를 계산했습니다.','녹화 기보 · 기기 시계 기준'),
'zh':('引擎','对局','开局','每步','等级分差','胜负未定','区间不含零','局面指数','不是胜率。沿用各引擎最近报告的评估。','评估不足，无法绘图。','每个引擎请求 350 MiB。未记录系统硬限制和峰值。','核查记录','退出前排名','仅供历史参考。缺少原裁判版本、程序哈希和非法落子坐标。','对相同开局重采样 1,000 次，逐次计算两者分差。','录像回放 · 设备时钟'),
'ja':('エンジン','対局数','開始手順','一手','点差','優劣は未確定','区間にゼロを含まず','形勢指数','勝率ではありません。各エンジンの直近の評価を引き継ぎます。','評価不足のためグラフなし。','各エンジンに350 MiBを要求。OSの強制制限とピークの記録はありません。','検証記録','撤回前の順位','当時の途中集計です。元の審判の版、実行ファイルのハッシュ、違反座標は不明です。','同じ開始手順を1,000回再抽出し、毎回点差を計算します。','録画再生 · 端末の時計'),
'vi':('Engine','Ván đấu','Khai cuộc','Mỗi nước','Chênh lệch','Chưa rõ ưu thế','Khoảng không chứa 0','Đánh giá thế cờ','Không phải xác suất thắng. Giữ đánh giá gần nhất của từng engine.','Không đủ đánh giá để vẽ.','Đề nghị 350 MiB mỗi engine. Không có giới hạn hệ điều hành hay số đo đỉnh.','Kiểm tra','Trước khi rút','Kết quả tạm thời. Thiếu phiên bản trọng tài, mã băm và tọa độ sai.','Tính chênh lệch trên 1.000 mẫu khai cuộc ghép cặp.','Phát lại · giờ thiết bị'),
'ru':('Движки','Партии','Дебюты','На ход','Разница','Лидер не определён','Ноль вне интервала','Оценка позиции','Не вероятность победы. Сохраняются последние оценки движков.','Недостаточно оценок для графика.','Запрошено 350 МиБ на движок. Нет лимита ОС и данных о пике.','Проверка','До отзыва','Промежуточные итоги. Неизвестны версия судьи, хеши программ и координаты нарушений.','Разница по 1 000 парных выборок одних и тех же дебютов.','Запись · часы устройства')}
OLD='https://github.com/gomokurank/gomokurank.github.io'
REV='3cb991b68ab8debda09ff118200f1fc00b58f112'
def localize(t,r,l):
    c=COPY[l]
    t.update(est=c[7],eg=c[8],eg0=c[9],bcn=c[15])
    t['eg1']='{x} · '+c[8]
    t['rt'][-1]=(t['rt'][-1][0],c[14])
    t['wng']=t['ahd']
    r[2]=(r[2][0],'Intel Xeon 2.1 GHz · 1 CPU core · GPU × · '+c[10])


def pairs(ix,elo,bs,cell,pts):
    data={}
    for a,b in sorted(cell,key=lambda ab:-elo[ix[ab[0]]]):
        if b+'+'+a in data:
            gap,low,high,w,d,l=data[b+'+'+a]
            data[a+'+'+b]=[-gap,-high,-low,l,d,w]
            continue
        i,j=ix[a],ix[b]
        dist=sorted(x-y for x,y in zip(bs[i],bs[j]))
        games=cell[a,b]
        data[a+'+'+b]=[round(elo[i]-elo[j],1),round(dist[24],1),round(dist[974],1),
                       *[sum(pts(g,a)==v for g in games) for v in (1,.5,0)]]
    return data

ICONS=['M5 5h14v14H5z M9 9h6v6H9z M9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3',
'M3 4h18v16H3z M8 4v16M16 4v16M3 9h18M3 15h18',
'M12 2l10 6-10 6L2 8z M2 12l10 6 10-6M2 16l10 6 10-6',
'M12 5a8 8 0 1 0 .01 0 M12 9v4l3 2 M9 2h6']
def mast(l,t,n,k,o,date,L):
    stats=''.join(f'<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg><span>{label}</span><b>{v}</b></li>' for d,label,v in zip(ICONS,COPY[l],(k,n,o,t["facts"][0][0])))
    return f"""<div class="mast"><div class="w"><div><small>RENJU &nbsp; / &nbsp; 15 × 15 &nbsp; · &nbsp; {date}</small><h1>{t['h1']}</h1></div><ul>{stats}</ul></div></div>"""

def comparison(l,t,L,names,data,order):
    c=COPY[l]
    def select(idx):
        options=''.join(f'<option value="{i}" {"selected" if i==order[idx] else ""}>{names[i]}</option>' for i in order)
        return f'<select aria-label="{t["filt" if not idx else "opp"]}">{options}</select>'
    key='+'.join(order[:2])
    d,lo,hi,w,x,y=data[key]
    return f"""<div class="compare" data-pairs='{escape(json.dumps(data,separators=(",",":")))}' data-labels='{escape(json.dumps(c[5:7]))}'>
    <div class="duel">{select(0)}<b>VS</b>{select(1)}</div>
    <div aria-live="polite"><div class="outcome"><strong>{c[4]} <output>{d:+}</output></strong><span>{c[5] if lo<=0<=hi else c[6]}</span></div>
    <div class="interval"><i></i><b></b></div>
    <div class="values"><span>{t['cols'][2]} <b>{lo:+} … {hi:+}</b></span><a href="{L('games/')}#{key}">{t['wdl']} <b>{w}–{x}–{y}</b> ↗</a></div></div>
    <small>{c[14]}</small></div>"""

def archive(l,t,old):
    c=COPY[l]
    rows=''.join(f'<tr><td>{i}</td><td>{escape(r["name"])}</td><td>{r["elo"]}</td><td>{r["games"]}</td></tr>' for i,r in enumerate(old,1))
    return f"""<details class="history"><summary>{c[12]} · 1,368</summary><p>{c[13]}</p>
    <div class="scroll"><table><thead><tr><th>#</th><th>{t['cols'][0]}</th><th>Elo</th><th>{t['cols'][4]}</th></tr></thead><tbody>{rows}</tbody></table></div>
    <a href="{OLD}/tree/{REV}">GitHub · {REV[:8]}</a> · <a href="https://raw.githubusercontent.com/gomokurank/gomokurank.github.io/{REV}/data/games.json">JSON</a></details>"""

