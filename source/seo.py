"""Search copy and answer data. All answers are rendered as visible HTML too.

These are descriptions of this benchmark, not claims of a universal world title.
Keep publication dates separate from the frozen season's game dates.
"""
import html

UPDATED = "2027-01-02"
# Public ownership token supplied by Google Search Console, not a credential.
GOOGLE_VERIFICATION = "AjypOlXXqQq27fd0ke4irknd4yZAad4DDF3MTZC_-NM"
YOUTUBE = "https://www.youtube.com/@gomokurank"
COPY = {
    "en": ("Gomoku AI Ranking & Renju Engine Games | Gomoku Rank",
           "Compare {e} Gomoku AI engines including Rapfi across {n} published Renju games. Explore Blitz Elo, head-to-head results, replays and downloadable SGF records.",
           "Gomoku AI questions, answered", "Gomoku AI ranking FAQ | Gomoku Rank", "Read all questions and sources", "Sources and verification"),
    "ko": ("오목 AI 순위·렌주 엔진 비교와 기보 | 고모쿠랭크",
           "Rapfi를 포함한 오목 AI {e}개를 공개 렌주 대국 {n}판으로 비교합니다. 블리츠 Elo 순위, 상대 전적, 한 수씩 보는 기보와 SGF 다운로드를 확인하세요.",
           "오목 AI, 궁금한 점을 확인하세요", "오목 AI 순위·기보 자주 묻는 질문 | 고모쿠랭크", "전체 질문과 근거 보기", "근거와 검증"),
    "zh": ("五子棋 AI 排名、连珠引擎对比与棋谱 | Gomoku Rank",
           "通过 {n} 局公开连珠对局比较 Rapfi 等 {e} 个五子棋 AI 引擎。查看快棋 Elo 排名、交手成绩、逐手回放并下载 SGF 棋谱。",
           "五子棋 AI 常见问题", "五子棋 AI 排名与棋谱常见问题 | Gomoku Rank", "查看全部问题与依据", "依据与核查"),
    "ja": ("五目並べAIランキング・連珠エンジン比較と棋譜 | Gomoku Rank",
           "Rapfiを含む五目並べAI {e} エンジンを公開連珠対局 {n} 局で比較。ブリッツのElo、直接対戦成績、一手ずつの棋譜再生とSGFダウンロードを確認できます。",
           "五目並べAIの疑問に答えます", "五目並べAIランキング・棋譜のFAQ | Gomoku Rank", "全質問と根拠を見る", "根拠と検証"),
    "vi": ("Xếp hạng AI cờ caro, Gomoku và kỳ phổ | Gomoku Rank",
           "So sánh {e} engine AI Gomoku, gồm Rapfi, qua {n} ván Renju công khai. Xem Elo Blitz, đối đầu, phát lại từng nước và tải kỳ phổ SGF. Các ván dùng luật Renju.",
           "Giải đáp về AI Gomoku", "Câu hỏi về xếp hạng AI Gomoku | Gomoku Rank", "Xem mọi câu hỏi và nguồn", "Nguồn và kiểm chứng"),
    "ru": ("Рейтинг ИИ гомоку, движки рэндзю и партии | Gomoku Rank",
           "Сравните {e} движков ИИ гомоку, включая Rapfi, по {n} открытым партиям рэндзю. Рейтинг Elo Blitz, личные встречи, просмотр по ходам и загрузка SGF.",
           "Ответы об ИИ гомоку", "Вопросы о рейтинге ИИ гомоку и партиях | Gomoku Rank", "Все вопросы и источники", "Источники и проверка"),
}

# Positional fields are filled from the published dataset, not copied ratings.
ANSWERS = {
"en": [
 ("Which Gomoku AI is strongest in this ranking?", "In the completed Blitz Season 0 ({date}), {first} has {elo} Elo and {second} has {elo2}. Their paired 95% rating-gap interval is {lo} to {hi}, so this test does not establish a clear lead between them. This is a one-second-per-move Renju benchmark, not a universal world ranking."),
 ("Where can I watch or download real Gomoku AI games?", "Gomoku Rank publishes all {n} Season 0 games between {e} engines. Open a game to replay every recorded move, or download SGF, CSV and JSON from the games archive. The game records and ratings are available under CC BY 4.0 with attribution."),
 ("What is the difference between Blitz and Classic?", "Blitz Season 0 is complete: one second per move, 24 fixed openings with colours swapped. Classic Season 1 is in preparation, with 180 seconds per engine per game, at most 30 seconds per move and 100 sealed openings. Classic has no games or ratings yet. Never mix the two lists."),
 ("Are these Elo ratings human ranks or playing strength certificates?", "No. A Bradley–Terry model fits the results of this engine pool on the Elo scale, centred at 2000. The ratings apply to these versions and test conditions. They are not human dan ranks, app points or directly comparable to Gomocup ratings."),
 ("Is the evaluation graph a win probability?", "No. It is a relative index from the engines' own reports, not a calibrated probability. Fixed opening moves have no measured search evaluation in this run, so their estimates are hidden. Missing reports and recorded final results are distinguished."),
 ("Is Gomoku Rank independent of the participating engines?", "The operator also develops komi-omok, which participates in Blitz Season 0. This conflict is disclosed. The site publishes records, rules and rating calculations, but original Season 0 binary and referee hashes are unavailable. Gomoku Rank is not affiliated with Gomocup or a governing federation.")],
"ko": [
 ("가장 강한 오목 AI는 무엇인가요?", "완료된 블리츠 시즌 0({date})에서 {first}는 {elo} Elo, {second}는 {elo2}입니다. 두 엔진의 점수 차이 95% 구간은 {lo}~{hi}로, 이 실험에서 확실한 우열은 확인되지 않았습니다. 한 수 1초 렌주 조건의 비교이며 보편적인 세계 순위는 아닙니다."),
 ("실제 오목 AI 기보를 어디서 보거나 내려받나요?", "고모쿠랭크는 시즌 0의 엔진 {e}개 대국 {n}판을 전부 공개합니다. 각 기보에서 수순을 재생하거나 기보 목록에서 SGF·CSV·JSON을 내려받을 수 있습니다. 기보와 점수 데이터는 출처를 표시하는 CC BY 4.0으로 이용할 수 있습니다."),
 ("블리츠와 클래식은 어떻게 다른가요?", "블리츠 시즌 0은 한 수 1초, 시작 수순 24개에서 흑백을 바꿔 진행했고 완료됐습니다. 클래식 시즌 1은 엔진마다 한 판 180초, 한 수 최대 30초와 봉인한 시작 수순 100개로 준비 중입니다. 클래식 기보와 점수는 아직 없으며 두 순위는 섞지 않습니다."),
 ("Elo 점수가 사람의 단수나 실력 인증인가요?", "아닙니다. 참가 엔진의 결과를 Bradley–Terry 모형으로 맞추고 평균 2000인 Elo 척도로 나타낸 상대 점수입니다. 해당 버전과 실험 조건에서만 비교하며, 사람의 단수·앱 점수·Gomocup 점수와 직접 환산하지 않습니다."),
 ("형세 그래프는 실제 승률인가요?", "아닙니다. 엔진이 스스로 보고한 평가의 상대 지수이며 보정된 승리 확률이 아닙니다. 미리 놓인 시작 수순은 이번 대국에서 탐색한 평가가 없어 표시를 숨깁니다. 평가 누락과 실제 최종 결과도 구분합니다."),
 ("고모쿠랭크와 참가 엔진은 어떤 관계인가요?", "운영자는 블리츠 시즌 0 참가작 komi-omok의 개발자이기도 하며 이를 공개합니다. 기보·규정·점수 계산을 제공하지만 시즌 0 당시 실행 파일과 심판의 원본 해시는 없습니다. Gomocup이나 국제 연맹이 운영·공인하는 사이트는 아닙니다.")],
"zh": [
 ("哪个五子棋 AI 最强？", "在已结束的快棋第 0 赛季（{date}）中，{first} 为 {elo} Elo，{second} 为 {elo2}。两者分差的配对 95% 区间为 {lo} 至 {hi}，尚不能确认明显领先。这是每步 1 秒的连珠测试，并非通用世界排名。"),
 ("在哪里观看或下载真实的五子棋 AI 棋谱？", "Gomoku Rank 公开第 0 赛季 {e} 个引擎的全部 {n} 局棋谱。可逐手回放，或从棋谱页下载 SGF、CSV 和 JSON。棋谱及等级分数据采用 CC BY 4.0，使用时须注明出处。"),
 ("快棋与经典有什么区别？", "快棋第 0 赛季已结束：每步 1 秒，24 个固定开局交换黑白。经典第 1 赛季仍在筹备，每个引擎每局 180 秒、每步最多 30 秒，使用 100 个封存开局。经典尚无对局和等级分，不能混用两张榜单。"),
 ("Elo 等级分能换算为人类段位吗？", "不能。本站用 Bradley–Terry 模型拟合参赛引擎的成绩，以平均 2000 的 Elo 尺度表示相对表现。它只适用于这些版本和测试条件，不能直接换算为人类段位、应用积分或 Gomocup 等级分。"),
 ("局面评估曲线是真实胜率吗？", "不是。它是引擎自行报告的相对评估，并非经过校准的胜率。预设开局没有本次搜索的评估，因此隐藏其估值。缺失评估与最终实际结果也分别显示。"),
 ("Gomoku Rank 与参赛引擎有何关系？", "运营者也开发参赛引擎 komi-omok，并公开此利益关系。本站提供棋谱、规则和评分计算，但缺少第 0 赛季原始程序及裁判的哈希。本站不隶属于 Gomocup 或国际棋类协会。")],
"ja": [
 ("最強の五目並べAIはどれですか？", "終了したブリッツ・シーズン0（{date}）では、{first} が {elo} Elo、{second} が {elo2}です。両者の点差の対応あり95%区間は {lo}～{hi} で、明確な優劣は確認できません。一手1秒の連珠テストであり、普遍的な世界ランキングではありません。"),
 ("実際の五目並べAIの棋譜はどこで見られますか？", "Gomoku Rankはシーズン0の {e} エンジンによる全 {n} 局を公開しています。各棋譜を一手ずつ再生し、一覧からSGF・CSV・JSONを取得できます。棋譜と点数データは、出典を示すCC BY 4.0で利用できます。"),
 ("ブリッツとクラシックの違いは？", "ブリッツ・シーズン0は一手1秒、固定開始手順24件で黒白を交換して実施し、終了しました。クラシック・シーズン1は各エンジン一局180秒、一手最大30秒、封印開始手順100件で準備中です。まだ対局や点数はなく、両方の順位は混ぜません。"),
 ("Eloは人間の段位や実力認定ですか？", "違います。参加エンジンの結果をBradley–Terryモデルで推定し、平均2000のElo尺度で示した相対評価です。この版とテスト条件だけに適用され、人間の段位、アプリの点数、Gomocupの点数に直接換算できません。"),
 ("形勢グラフは本当の勝率ですか？", "違います。エンジン自身の報告から作る相対指数で、校正された勝率ではありません。設定済みの開始手順には今回の探索評価がないため、表示を隠しています。評価の欠測と実際の最終結果も区別します。"),
 ("Gomoku Rankと参加エンジンの関係は？", "運営者は参加作komi-omokの開発者でもあり、この関係を開示しています。棋譜・規定・点数計算を公開していますが、シーズン0当時の実行ファイルと審判の元のハッシュはありません。Gomocupや国際連盟の公認サイトではありません。")],
"vi": [
 ("AI Gomoku nào mạnh nhất?", "Trong Blitz mùa 0 đã kết thúc ({date}), {first} đạt {elo} Elo và {second} đạt {elo2}. Khoảng 95% ghép cặp của chênh lệch là {lo} đến {hi}, nên chưa xác nhận bên nào hơn rõ rệt. Đây là thử nghiệm Renju một giây mỗi nước, không phải thứ hạng thế giới phổ quát."),
 ("Xem và tải kỳ phổ AI Gomoku thật ở đâu?", "Gomoku Rank công bố đủ {n} ván mùa 0 của {e} engine. Có thể phát lại từng nước hoặc tải SGF, CSV và JSON từ kho kỳ phổ. Kỳ phổ và điểm được cấp phép CC BY 4.0, cần ghi nguồn."),
 ("Blitz khác Classic thế nào?", "Blitz mùa 0 đã xong: một giây mỗi nước, 24 khai cuộc cố định và đổi màu quân. Classic mùa 1 đang chuẩn bị, mỗi engine có 180 giây một ván, tối đa 30 giây mỗi nước và 100 khai cuộc niêm phong. Classic chưa có ván hay điểm; không trộn hai bảng."),
 ("Elo này có đổi thành đẳng của người chơi không?", "Không. Mô hình Bradley–Terry khớp kết quả của nhóm engine trên thang Elo có trung bình 2000. Điểm chỉ áp dụng cho các phiên bản và điều kiện thử này, không đổi trực tiếp thành đẳng, điểm ứng dụng hoặc Elo Gomocup."),
 ("Đồ thị thế cờ có phải xác suất thắng?", "Không. Đây là chỉ số tương đối từ đánh giá do engine tự báo, chưa được hiệu chuẩn thành xác suất. Các nước khai cuộc đặt sẵn không có đánh giá tìm kiếm của ván này nên được ẩn. Thiếu đánh giá và kết quả cuối được phân biệt."),
 ("Gomoku Rank có liên quan đến engine tham gia không?", "Người vận hành cũng phát triển komi-omok, một engine dự Blitz mùa 0, và công khai quan hệ này. Có kỳ phổ, luật và cách tính điểm nhưng thiếu mã băm chương trình và trọng tài gốc của mùa 0. Trang không thuộc Gomocup hay liên đoàn quốc tế.")],
"ru": [
 ("Какой ИИ гомоку самый сильный?", "В завершённом Blitz сезона 0 ({date}) у {first} — {elo} Elo, у {second} — {elo2}. Парный 95% интервал разницы: от {lo} до {hi}, поэтому явное превосходство не установлено. Это тест рэндзю с секундой на ход, а не универсальный мировой рейтинг."),
 ("Где смотреть и скачать настоящие партии ИИ гомоку?", "Gomoku Rank публикует все {n} партий сезона 0 между {e} движками. Их можно просматривать по ходам или скачать в SGF, CSV и JSON. Партии и рейтинги доступны по CC BY 4.0 с указанием источника."),
 ("Чем Blitz отличается от Classic?", "Blitz сезона 0 завершён: секунда на ход, 24 фиксированных дебюта со сменой цветов. Classic сезона 1 готовится: 180 секунд на партию каждому движку, максимум 30 секунд на ход, 100 запечатанных дебютов. Партий и рейтингов Classic ещё нет. Таблицы нельзя смешивать."),
 ("Можно ли перевести этот Elo в человеческие даны?", "Нет. Модель Брэдли–Терри оценивает результаты этого состава по шкале Elo со средним 2000. Рейтинг относится только к данным версиям и условиям; он не переводится напрямую в даны, очки приложения или рейтинг Gomocup."),
 ("График оценки показывает вероятность победы?", "Нет. Это относительный индекс из собственных оценок движков, не калиброванная вероятность. Для заранее заданных дебютных ходов нет оценки поиска в этой партии, поэтому она скрыта. Отсутствие оценки и фактический итог отображаются отдельно."),
 ("Связан ли Gomoku Rank с участниками?", "Оператор также разрабатывает komi-omok, участника Blitz сезона 0, и раскрывает эту связь. Опубликованы партии, правила и расчёт рейтинга, но исходные хеши программ и судьи сезона 0 недоступны. Сайт не связан с Gomocup или международной федерацией.")],
}


def questions(lang, rows, diffs, date, n, engines, existing):
    a, b = rows[:2]
    gap = diffs[a["id"] + "+" + b["id"]]
    values = dict(date=date, first=a["name"], elo=a["elo"], second=b["name"],
                  elo2=b["elo"], lo=gap[1], hi=gap[2], n=f"{n:,}", e=engines)
    return [(q, answer.format_map(values)) for q, answer in ANSWERS[lang]] + list(existing)


def schema(base, lang, pairs):
    prefix = "" if lang == "en" else lang + "/"
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "@id": base + prefix + "faq/#faq", "url": base + prefix + "faq/",
            "inLanguage": lang, "isPartOf": {"@id": base + "#site"},
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}}
                           for q, a in pairs]}


def render(pairs):
    return '<div class="answers">' + ''.join(
        f'<details id="answer-{i}"{" open" if i < 3 else ""}>'
        f'<summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>'
        for i, (q, a) in enumerate(pairs, 1)) + '</div>'
