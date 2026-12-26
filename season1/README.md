# Season 1 · Standard / 시즌 1 사전 등록

[Rules · 평가 규정](rules.md) · [Fairness charter · 공정성 헌장](charter.md) · [Commitment · 공개 봉인값](commitment.json) · [Generator](../source/season1.py)

**Registered before play.** The roster is open pending formal entry dates. No scores, entrants, reviewers or institutional endorsements are claimed here. Season 0 remains the public ranking.

| Metric | Protocol 1.0 |
|---|---|
| Rule | Renju 15 × 15, fixed positions, no swap |
| Clock | 180 s per side, 30 s maximum per move, no increment |
| Hardware | 1 physical core per game, 1 GiB per engine, no GPU |
| Openings | 100 × both colors, 26 three-ply families |
| Games | 200 per pair, 11,000 at 11 engines or 21,000 at 15 |
| Opening SHA-256 | `ba3010970df18037e5ff427f92f9f158dfd3a109262ba555ee1c4ee4c43be412` |

The original registration commit is the reference. The seed and openings are withheld until the schedule ends. Verify the revealed files against that commit with CPython 3.11. The public digest is a commitment to these bytes. It does not prove that all participants lack prior knowledge or that either side has equal winning chances.

## 한국어 요약

시즌 0 결과와 분리한 독립 렌주 엔진 평가입니다. 영어 규정 원문을 기준으로 합니다. 개막은 6수 34개, 8수 32개, 10수 34개입니다. 둘째 수는 직선·대각선 각 50개이며, 첫 세 수의 대칭 유형 26개를 각각 3~4회 포함했습니다. 각 조합이 같은 개막에서 흑백을 바꿔 두 판씩 둡니다.

흑은 정확히 다섯 돌이 우선이고 장목·사사·삼삼은 패배입니다. 백은 다섯 돌 이상이면 이깁니다. 개막 포함 200수에서 승패를 먼저 판정한 뒤 미결이면 무승부입니다. 시간 초과, 불법 착수, 엔진 오류와 엔진 메모리 한도 초과는 패배입니다. 호스트 장애는 양쪽 대국을 모두 다시 진행하고 기록을 남깁니다.

운영자가 개발한 komi-omok에도 동일한 규정을 적용합니다. 개막 접근자는 참가 버전을 선택하거나 조정할 수 없습니다. 이해관계자는 해당 이의 판정에서 빠집니다. 운영자 엔진을 제외한 보조 순위도 계산합니다. 개막 유출이나 중대한 규정 오류가 발생하면 기존 기록을 보존하고 새 버전으로 재등록합니다.

정식 접수 기간은 공지 후 최소 14일입니다. 참가 명단과 실행 환경을 고정하고 외부 검토자 2명의 사전 확인 및 비용 승인을 받아야 대국을 시작합니다. 개막을 포함한 결과와 증빙 공개 후 14일간 이의신청을 받고 독립 재계산과 검토를 거쳐 확정합니다. 이번 등록은 대국 시작이나 외부 검증 완료를 뜻하지 않습니다.

## Execution plan · 실행 환경

The organizer plans to run Season 1 in Claude's cloud environment. The GCP estimate in `source/budget.py` is a comparison scenario only. No cloud capacity, runtime or cost is assumed. This note leaves the registered protocol and commitment at `d7b4e500` unchanged.

- Confirm the actual Linux x86-64 worker supports dedicated physical cores, process-tree memory limits, inactive-engine suspension and persistent checkpoints. Test with unrelated fixtures only. Document the measured throughput, session limits and cost before approval.
- Use a Season 1 runner after review. The current Season 0 arena has a different clock and cannot score this tournament. Do not silently relax the protocol if the worker lacks isolation.
- Keep the opening file outside the checkout. The custodian verifies it with `python -B source/season1.py verify PRIVATE_DIRECTORY` in a trusted environment. Provide only the verified openings to the isolated match controller after registration and approval. Keep the seed offline until reveal. Never expose the full file to an entrant or commit it before reveal.

시즌 1은 Claude 클라우드에서 진행할 예정입니다. GCP 견적은 비교용입니다. 실행 환경 검증과 예산 승인, 외부 검토를 마친 뒤에만 공식 대국을 시작합니다. 봉인 원본과 시드는 공개 저장소에 포함되지 않습니다.
