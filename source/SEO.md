# Search visibility maintenance

Updated 2027-01-02. Search visibility is a measured objective, not a guaranteed ranking.

## Ownership and discovery

Use the URL-prefix Search Console property `https://gomokurank.github.io/`.
Its public HTML verification token is maintained in `seo.py` and emitted in the
root homepage head on every build. Do not remove it after verification.
Submit `https://gomokurank.github.io/sitemap.xml` in that property.
Do not use the Google Indexing API for ordinary pages: it is not a general
website-submission API. Use Search Console URL inspection when needed.

## Content and structured data

- Six language versions have self-canonicals and reciprocal alternate links.
- The sitemap includes only canonical HTML pages, plus x-default alternates.
- `/faq/` and its five translations contain 10 visible answers each. Their
  FAQPage JSON-LD and `/data/search-answers.json` use the same answers.
- The first three answers also appear on the corresponding ranking homepages.
- Dataset, engine, breadcrumb and ranking structures remain tied to real data.
- The editorial modification date is separate from the frozen game-data date.
- No star reviews, universal world titles or human-dan conversions are invented.
- `llms.txt` is an optional convenience for consumers that support it. It is
  not a Google ranking factor or an AI indexing registration mechanism.
- Google discontinued FAQ rich results in May 2026. FAQPage is maintained as
  descriptive schema, without promising a Google rich result or AI citation.

Official references:

- https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- https://developers.google.com/search/updates
- https://support.google.com/webmasters/answer/9008080
- https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap

## Top-10 objective

Start with precise comparison intent rather than the single generic word
"gomoku". The current site is a benchmark and replay archive, not an online
multiplayer service. Align search promises to that product.

| Query family | Landing page |
|---|---|
| Gomoku AI ranking, Renju engine ranking | `/` |
| 오목 AI 순위, 오목 엔진 비교 | `/ko/` |
| 五目並べ AI ランキング, 連珠 エンジン | `/ja/` |
| 五子棋 AI 排名, 连珠 引擎 排名 | `/zh/` |
| xếp hạng AI Gomoku, engine cờ caro | `/vi/` (clearly label Renju rules) |
| рейтинг ИИ гомоку, движки рэндзю | `/ru/` |
| Rapfi Elo, Rapfi games, Rapfi vs rust-gomoku | engine and games pages |
| download Gomoku SGF, Renju game records | `/games/` |
| strongest Gomoku AI, Elo vs human dan | `/faq/` |

After discovery, record a 28-day Search Console baseline by country, query,
page and device. Keep branded and non-branded queries separate. Track clicks,
impressions, CTR and average position, including the number of relevant queries
with at least 30 impressions and average position <=10. The impression threshold
is a reporting convention, not a statistical significance claim. Average position
does not mean every user sees a stable top-10 result.

1. First 7 days: verify sitemap processing, indexability and intended canonicals.
2. Day 28: identify real query demand and relevant pages at positions 11–30.
   Improve those pages' opening answer, title and links using actual query data.
3. Days 29–60: publish evidence-led engine comparisons and annotated games,
   with conditions, sample sizes, uncertainty and source records attached.
4. Days 61–90: compare non-branded clicks and top-10-query coverage with the
   baseline. Keep useful changes; revise weak snippets and content gaps.

Earn links through useful SGF data, reproducible methods, engine authors and
actual community contributions. Do not buy artificial links, invent endorsements,
or mass-produce near-duplicate keyword pages. Publish new season results only
after the registered evaluation is complete; metadata edits cannot replace it.

## Checks

```
python -m compileall -q source
python source/build.py .
python source/verify.py .
python source/check-seo.py .
node source/check-ui.cjs
```

After deployment, request the live homepage, translated pages, FAQ, robots and
sitemap. Confirm the public verification token and answer data match the build.
