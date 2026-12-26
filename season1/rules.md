# Gomoku Rank · Season 1 Standard
**Protocol 1.0 · preregistered · no matches started at registration**

This independent benchmark uses 15×15 Renju with fixed starts. It is not a federation championship. Season 0 remains a separate pilot. This protocol supersedes the draft for Season 1 only. English is controlling.

## Field and schedule

- Invite all compatible entries, including returning engines. Target 15, minimum 11. One immutable build and configuration per engine. Publish the list, hashes, submission cutoff and eligibility decisions before any scored games. If capacity is exceeded, take complete eligible submissions in timestamp order. The operator has no reserved place.
- Each unordered pair plays all 100 openings twice, swapping Black and White. Each pair plays 200 games. Each engine plays 200 × (N − 1). Total games equal 100 × N × (N − 1). No early stopping, elimination or selective pairing.
- Order paired blocks by ascending SHA-256 of the UTF-8 string season1|opening-id|engine-a|engine-b with ASCII engine IDs sorted ascending. Lower ID starts as Black for even last digest byte, White for odd. Both legs use the same host slot and fresh processes. No book, persistent cache, pondering, network access or learning between games.

## Rules and resources

Fixed placements count toward 200 plies but consume no clock. Black moves next. No pass or swap. Exact five wins for Black before checking overline, double four or double three, which lose in that order. Only threes promotable by a legal non-winning move to an open four count. White wins with five or more. A win or foul on ply 200 precedes the move-limit draw.

Linux x86-64, one active CPU thread, one dedicated physical core per match, no GPU, no sibling workload. Suspend the inactive engine. Each process tree has its own cgroup v2 with memory.max 1,073,741,824 bytes and memory.swap.max 0. Record memory.peak and OOM events. Freeze the CPU model, OS, compiler, flags, wrapper, referee, weights, thread and cache settings in the run manifest. No mixed CPU models.

Each side has 180,000 ms total, no increment. Each response gets at most min(30,000 ms, remaining time). Use a monotonic clock with nanosecond accounting, no rounding before adjudication. Start on sending BOARD or TURN and end on receipt of a full coordinate line. Report actual remaining time through INFO. START handshake has a separate 30-second deadline per engine. An expired deadline, occupied or off-board coordinate, process exit, failed handshake or confirmed engine OOM loses. Log the offending side, time, reason and attempted coordinate where applicable. A host failure voids both legs. Preserve the incident log and rerun both legs with unchanged inputs. Unclear failures go to review.

## Sealed sample

The [commitment](commitment.json) covers the compact JSON array of [family ID, moves] entries with zero-based row-major coordinates, the secret 32-byte seed and normalized source files. The generator uses CPython 3.11. The center is followed by 50 orthogonal and 50 diagonal replies, representing 26 symmetry classes of the first three placements, three or four examples each. Opening lengths are 34 × 6, 32 × 8 and 34 × 10. All first-six boards are distinct under rotations, reflections and same-color reorderings. Exclude Season 0 first-six boards and equivalent final opening positions at the same ply across all published games.

The deterministic [screen](../source/season1.py) rejects terminal starts, existing fours, open-three shapes and candidate double fours for either color. Each side must have at least two units of five-cell potential and the ratio cannot exceed 2 to 1. These heuristics do not establish game-theoretic balance. No engine evaluations were used for selection. Publish results by length, side and family. Keep the openings private until the scored schedule ends. After reveal run `python source/season1.py verify PATH_TO_REVEAL` at this registration commit with seed.bin and openings.json in that directory.

## Statistical plan

Score wins 1, draws 0.5 and losses 0. Fit the Season 0 Bradley–Terry model with one virtual draw per engine against fixed strength 1, then center Elo at 2000. Use ASCII ID order, 600 sweeps from equal strengths and 150 warm-start sweeps per resample as in the registered source/build.py. Report the full W/D/L matrix, Black score, technical losses and pairwise rating gaps before rounding. Ratings apply only within this field and clock.

Resample whole three-ply families, stratified by second-move geometry. Draw 13 families with replacement in each stratum, retaining every opening, opponent and both colors within each selected family. Use CPython 3.11 Random(20261227), sorted canonical families, orthogonal first, 10,000 replicates. Report sorted indices 249 and 9749 (zero-based) for ratings and paired differences. A gap spanning zero is unresolved. Intervals are descriptive, not simultaneous guarantees. Report a sensitivity table excluding technical losses separately. No definitive standings before the complete schedule and audit.

