"""The two rating lists. Blitz is Season 0, finished. Classic is Season 1, registered in season1/ under the name Standard and not started."""
KEYS="blitz classic nav0 done soon blitzsub classicsub rkh page desc lead state statep steps ready todo diff rows cup cuph rules sealed badge esoon eday".split()
TEXT={
"en":["Blitz","Classic","Ranking","Season 0 · finished","Season 1 · in preparation","1 second a move","180 seconds a game, 30 at most for a move",
 "Blitz ranking · Season 0","Classic ranking","The Classic list of Gomoku Rank: renju engines with 180 seconds a game, up to 30 seconds a move and 1 GiB of memory. The rules and 100 sealed openings are registered. No games have been played yet.",
 "Longer games on the same 15×15 renju board. Classic has its own table, and its ratings are never mixed with Blitz.",
 "No games yet","The rules and 100 openings are registered. The start date, the computer and the list of engines are not decided yet, so there is no table to show.",
 ["Rules and fairness charter registered","100 openings chosen and sealed","Entries open for at least 14 days","Engines, computer and settings frozen, then checked by two outside reviewers","Games: 200 for every pair of engines","Openings and games published, 14 days for appeals, then the final table"],"Done","To do",
 "Blitz and Classic side by side",[("Time","1 second a move. Over 2 seconds loses","180 seconds a game for each engine, 30 at most for a move"),("Memory for each engine","350 MiB requested","1 GiB, enforced"),("Processor","1 core, shared in turn","1 physical core for each game, engines in turn"),("Openings","24, published","100, sealed until the games end"),("Games for each pair","48","200"),("Status","Finished, 2,640 games","In preparation")],
 "The 30-second and 180-second limits and the 1 GiB of memory match the second divisions of Gomocup 2026 (Freestyle 2 and Standard 2). Its renju league was longer, with up to 300 seconds a move and 1,000 a game. The computer and the openings are different here too, so Classic is not a copy of Gomocup, and this site is not affiliated with it.","How close is this to Gomocup?","Full rules and fairness charter","Fingerprint of the sealed openings (SHA-256)","Blitz · Season 0","No Classic games yet","Entries are not decided"],
"ko":["블리츠","클래식","순위","시즌 0 · 완료","시즌 1 · 대국 준비 중","한 수 1초","한 판 180초, 한 수 최대 30초",
 "블리츠 순위표 · 시즌 0","클래식 순위","고모쿠랭크의 클래식 순위입니다. 렌주 엔진이 한 판 180초, 한 수 최대 30초, 메모리 1GiB로 겨룹니다. 규정과 봉인한 시작 수순 100개를 등록했고, 아직 대국은 시작하지 않았습니다.",
 "같은 15×15 렌주를 더 긴 시간으로 둡니다. 순위표를 따로 만들며 블리츠 점수와 섞지 않습니다.",
 "대국 준비 중","규정과 시작 수순 100개를 등록했습니다. 시작일, 대국용 컴퓨터, 참가 엔진은 아직 정하지 않아 보여 드릴 순위가 없습니다.",
 ["규정과 공정성 헌장 등록","시작 수순 100개 선정과 봉인","참가 접수(최소 14일)","엔진, 컴퓨터, 설정을 고정하고 외부 검토자 2명이 확인","대국 진행(엔진 조합마다 200판)","시작 수순과 기보 공개, 이의신청 14일 뒤 순위 확정"],"완료","예정",
 "블리츠와 클래식 비교",[("시간","한 수 1초, 2초를 넘기면 패배","엔진마다 한 판 180초, 한 수 최대 30초"),("엔진별 메모리","350MiB 요청","1GiB로 강제 제한"),("CPU","1코어를 번갈아 사용","한 판에 물리 코어 1개를 번갈아 사용"),("시작 수순","24개, 공개","100개, 대국이 끝날 때까지 봉인"),("엔진 조합당 대국","48판","200판"),("상태","완료, 2,640판","대국 준비 중")],
 "한 수 30초, 한 판 180초와 메모리 1GiB는 고모컵 2026의 2부 리그(Freestyle 2, Standard 2)와 같습니다. 고모컵의 렌주 리그는 한 수 최대 300초, 한 판 1,000초로 더 깁니다. 컴퓨터와 시작 수순도 달라 고모컵을 그대로 옮긴 것은 아니며, 이 사이트는 고모컵과 관계가 없습니다.","고모컵과 얼마나 비슷한가요?","전체 규정과 공정성 헌장(영어)","봉인한 시작 수순의 지문(SHA-256)","블리츠 · 시즌 0","클래식 대국은 아직 없습니다","참가 엔진은 아직 정하지 않았습니다"],
"zh":["快棋","经典","排名","第 0 赛季 · 已结束","第 1 赛季 · 筹备中","每步 1 秒","每局 180 秒，每步最多 30 秒",
 "快棋排名 · 第 0 赛季","经典排名","Gomoku Rank 的经典排名：连珠引擎每局 180 秒、每步最多 30 秒、内存 1 GiB。规则和 100 个封存开局已登记，对局尚未开始。",
 "同样是 15×15 连珠，但用时更长。经典有独立的排名表，分数不与快棋混合。",
 "对局筹备中","规则和 100 个开局已登记。开始日期、所用计算机和参赛引擎尚未确定，因此还没有排名。",
 ["登记规则与公平章程","选定并封存 100 个开局","开放报名至少 14 天","冻结引擎、计算机和设置，并由两名外部审核者确认","进行对局（每对引擎 200 局）","公布开局和棋谱，经过 14 天申诉期后确定排名"],"已完成","待进行",
 "快棋与经典对比",[("用时","每步 1 秒，超过 2 秒判负","每个引擎每局 180 秒，每步最多 30 秒"),("每个引擎的内存","请求 350 MiB","强制限制 1 GiB"),("处理器","1 个核心，轮流使用","每局 1 个物理核心，轮流使用"),("开局","24 个，已公开","100 个，对局结束前封存"),("每对引擎的局数","48","200"),("状态","已结束，共 2,640 局","筹备中")],
 "每步 30 秒、每局 180 秒和 1 GiB 内存与 Gomocup 2026 的第二级联赛（Freestyle 2 和 Standard 2）相同。其连珠联赛更长，每步最多 300 秒、每局 1,000 秒。计算机和开局也不同，因此经典并不是 Gomocup 的翻版，本站与 Gomocup 也没有关联。","与 Gomocup 有多接近？","完整规则与公平章程（英文）","封存开局的指纹（SHA-256）","快棋 · 第 0 赛季","尚无经典对局","参赛引擎尚未确定"],
"ja":["ブリッツ","クラシック","ランキング","シーズン0 · 終了","シーズン1 · 準備中","一手1秒","一局180秒、一手最大30秒",
 "ブリッツ順位表 · シーズン0","クラシックランキング","Gomoku Rank のクラシックランキング。連珠エンジンが一局180秒、一手最大30秒、メモリ1GiBで対戦します。規定と封印した開始手順100件を登録済みで、対局はまだ始まっていません。",
 "同じ15×15の連珠を、より長い持ち時間で打ちます。順位表は別に作り、ブリッツの点数とは混ぜません。",
 "対局準備中","規定と開始手順100件を登録しました。開始日、使用する計算機、参加エンジンは未定のため、まだ順位はありません。",
 ["規定と公正憲章の登録","開始手順100件の選定と封印","参加受付（14日以上）","エンジン、計算機、設定を固定し、外部の確認者2名が確認","対局（組み合わせごとに200局）","開始手順と棋譜を公開し、14日間の異議申し立て後に順位を確定"],"完了","予定",
 "ブリッツとクラシックの比較",[("時間","一手1秒、2秒を超えると負け","各エンジン一局180秒、一手最大30秒"),("エンジンごとのメモリ","350MiBを要求","1GiBに強制制限"),("CPU","1コアを交互に使用","一局に物理コア1個を交互に使用"),("開始手順","24件、公開","100件、対局終了まで封印"),("組み合わせごとの対局数","48局","200局"),("状態","終了、2,640局","準備中")],
 "一手30秒、一局180秒、メモリ1GiBは Gomocup 2026 の2部リーグ（Freestyle 2、Standard 2）と同じです。Gomocup の連珠リーグは一手最大300秒、一局1,000秒とさらに長くなります。計算機と開始手順も異なるため Gomocup の再現ではなく、当サイトは Gomocup とは関係ありません。","Gomocup とどのくらい近いですか？","規定と公正憲章の全文（英語）","封印した開始手順の指紋（SHA-256）","ブリッツ · シーズン0","クラシックの対局はまだありません","参加エンジンは未定です"],
"vi":["Chớp","Cổ điển","Xếp hạng","Mùa 0 · đã xong","Mùa 1 · đang chuẩn bị","1 giây mỗi nước","180 giây mỗi ván, tối đa 30 giây mỗi nước",
 "Xếp hạng cờ chớp · Mùa 0","Xếp hạng cổ điển","Bảng cổ điển của Gomoku Rank: engine renju có 180 giây mỗi ván, tối đa 30 giây mỗi nước và 1 GiB bộ nhớ. Luật và 100 khai cuộc niêm phong đã được đăng ký. Chưa có ván nào được đấu.",
 "Vẫn là renju 15×15 nhưng thời gian dài hơn. Bảng cổ điển có xếp hạng riêng, không trộn điểm với cờ chớp.",
 "Đang chuẩn bị thi đấu","Luật và 100 khai cuộc đã được đăng ký. Ngày bắt đầu, máy tính và danh sách engine chưa được quyết định nên chưa có bảng xếp hạng.",
 ["Đăng ký luật và cam kết công bằng","Chọn và niêm phong 100 khai cuộc","Nhận đăng ký ít nhất 14 ngày","Cố định engine, máy tính và thiết lập, rồi hai người ngoài kiểm tra","Thi đấu: 200 ván cho mỗi cặp engine","Công bố khai cuộc và ván đấu, 14 ngày khiếu nại, rồi chốt bảng"],"Đã xong","Sẽ làm",
 "So sánh cờ chớp và cổ điển",[("Thời gian","1 giây mỗi nước, quá 2 giây thì thua","Mỗi engine 180 giây mỗi ván, tối đa 30 giây mỗi nước"),("Bộ nhớ mỗi engine","Đề nghị 350 MiB","Giới hạn cứng 1 GiB"),("Bộ xử lý","1 nhân, thay phiên dùng","1 nhân vật lý mỗi ván, thay phiên dùng"),("Khai cuộc","24, đã công bố","100, niêm phong đến khi đấu xong"),("Số ván mỗi cặp","48","200"),("Trạng thái","Đã xong, 2.640 ván","Đang chuẩn bị")],
 "Giới hạn 30 giây mỗi nước, 180 giây mỗi ván và 1 GiB bộ nhớ giống các giải hạng hai của Gomocup 2026 (Freestyle 2 và Standard 2). Giải renju của Gomocup dài hơn: tối đa 300 giây mỗi nước và 1.000 giây mỗi ván. Máy tính và khai cuộc ở đây cũng khác, nên bảng này không phải bản sao của Gomocup và trang này không liên kết với Gomocup.","Giống Gomocup đến mức nào?","Toàn văn luật và cam kết công bằng (tiếng Anh)","Mã băm của khai cuộc niêm phong (SHA-256)","Cờ chớp · Mùa 0","Chưa có ván cổ điển","Danh sách engine chưa được quyết định"],
"ru":["Блиц","Классика","Рейтинг","Сезон 0 · завершён","Сезон 1 · подготовка","1 секунда на ход","180 секунд на партию, не более 30 на ход",
 "Блиц-рейтинг · Сезон 0","Классический рейтинг","Классический рейтинг Gomoku Rank: движки рэндзю, 180 секунд на партию, не более 30 секунд на ход, 1 ГиБ памяти. Правила и 100 запечатанных дебютов зарегистрированы. Партий ещё не было.",
 "То же рэндзю 15×15, но с более долгим контролем. У классики своя таблица, её очки не смешиваются с блицем.",
 "Идёт подготовка","Правила и 100 дебютов зарегистрированы. Дата начала, компьютер и список движков ещё не определены, поэтому таблицы пока нет.",
 ["Правила и хартия честной игры зарегистрированы","100 дебютов выбраны и запечатаны","Приём заявок не менее 14 дней","Движки, компьютер и настройки фиксируются, их проверяют два внешних рецензента","Партии: по 200 на каждую пару","Публикация дебютов и партий, 14 дней на апелляции, затем итоговая таблица"],"Готово","Предстоит",
 "Блиц и классика",[("Время","1 секунда на ход, больше 2 секунд – поражение","180 секунд на партию каждому, не более 30 на ход"),("Память на движок","Запрошено 350 МиБ","Жёсткий предел 1 ГиБ"),("Процессор","1 ядро по очереди","1 физическое ядро на партию, по очереди"),("Дебюты","24, опубликованы","100, запечатаны до конца партий"),("Партий на пару","48","200"),("Состояние","Завершён, 2 640 партий","Подготовка")],
 "Лимиты 30 секунд на ход, 180 секунд на партию и 1 ГиБ памяти совпадают со вторыми дивизионами Gomocup 2026 (Freestyle 2 и Standard 2). Лига рэндзю там длиннее: до 300 секунд на ход и 1000 на партию. Компьютер и дебюты здесь тоже другие, поэтому классика не повторяет Gomocup, и сайт с ним не связан.","Насколько это похоже на Gomocup?","Полные правила и хартия (на английском)","Отпечаток запечатанных дебютов (SHA-256)","Блиц · Сезон 0","Классических партий пока нет","Список движков ещё не определён"]}
for _l,_v in TEXT.items():assert len(_v)==len(KEYS),(_l,len(_v),len(KEYS))
TX={l:dict(zip(KEYS,v)) for l,v in TEXT.items()}
BOLT="M13 2L4 14h7l-1 8 9-12h-7z";GLASS="M6 2h12M6 22h12M7 2v4l5 6 5-6V2M7 22v-4l5-6 5 6v4"
CHECK="M5 12l5 5 9-10"
def switch(l,L,now):
    """The two lists as a pair of tabs, shown under the masthead of both."""
    x=TX[l]
    return '<nav class="tracks w">'+"".join(f'<a href="{L(p)}"{" aria-current=page" if k==now else ""}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg><b>{x[k]}</b><span>{x[k+"sub"]}</span><i>{x[s]}</i></a>' for k,p,d,s in(("blitz","",BOLT,"done"),("classic","classic/",GLASS,"soon")))+"</nav>"
def classic(l,L,repo,sha):
    x=TX[l];stats=((x["rows"][0][0],"180 s"),(x["rows"][1][0],"1 GiB"),(x["rows"][3][0],"100"),(x["rows"][4][0],"200"))
    steps="".join(f'<li class="{"ok" if k<2 else ""}"><i>{"<svg viewBox=%s0 0 24 24%s aria-hidden=true><path d=%s%s%s/></svg>"%(chr(34),chr(34),chr(34),CHECK,chr(34)) if k<2 else k+1}</i><span>{s}<small>{x["ready"] if k<2 else x["todo"]}</small></span></li>' for k,s in enumerate(x["steps"]))
    rows="".join(f'<tr><th>{a}</th><td data-l="{x["blitz"]}">{b}</td><td data-l="{x["classic"]}">{c}</td></tr>' for a,b,c in x["rows"])
    return f"""<div class="mast"><div class="w"><div><small>RENJU &nbsp; / &nbsp; 15 × 15</small><h1>{x['page']}</h1></div><ul>{"".join(f'<li><span>{a}</span><b>{b}</b></li>' for a,b in stats)}</ul></div></div>
{switch(l,L,"classic")}
<div class="w cl"><section class="card now"><div><h2>{x['state']}</h2><p>{x['statep']}</p><p class="mut">{x['lead']}</p></div><ol class="steps">{steps}</ol></section>
<section class="card"><h2>{x['diff']}</h2><div class="scroll"><table class="versus"><thead><tr><th></th><th>{x['blitz']}</th><th>{x['classic']}</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section class="card" id="gomocup"><h2>{x['cuph']}</h2><p>{x['cup']} <a href="https://gomocup.org/results/gomocup-result-2026/">Gomocup 2026</a></p><p><a href="{repo}/tree/main/season1">{x['rules']}</a></p><p class="sm mut">{x['sealed']}<br><code>{sha}</code></p></section></div>"""
