# Gomoku Rank

A ranking of renju engines with every game published: https://gomokurank.github.io/

The pages at the top level are generated. Edit the files in `source/` and rebuild:

    python3 -m compileall -q source
    python3 source/build.py .                                                      # replays the public records and writes the site
    python3 source/verify.py .

- `source/src/text.py`: all page text in six languages, the engine list and the rules.
- `source/build.py`: ratings, pages, broadcast schedule, data files and sitemap. `BASE` at the top is the site address.
- `source/arena/`: the match manager (Gomocup protocol), the openings, and the small fronts used to run XL and Carbon on Linux.
- Carbon stores 32-bit hashes in `ULONG`, which is 64 bits wide on Linux, so its build sets `ULONG` to `unsigned int`. PentaZen, Mintaka and Monas build for Linux unchanged.
- komi-omok 2.0-dev is in development and its code is not public.
- Pela and SlowRenju were built with the Linux wrappers in [Tengen](https://github.com/SXKA/tengen/tree/master/engines).
- `data/`: all games as JSON, CSV and SGF.

The game records and ratings in `data/` are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit Gomoku Rank with a link to https://gomokurank.github.io/.

Engine programs are not included. Each engine's page links to its source.
The font is Schibsted Grotesk, SIL Open Font License (`font/OFL.txt`).

To enter an engine, [open an issue](https://github.com/gomokurank/gomokurank.github.io/issues/new) with a link to it.

## Auditing the public season

Use Python 3.11 with UTF-8. No engine or external package is needed to rebuild the published season. Build in a clean checkout. The data license covers game records and ratings. No separate license grant for the site code is specified here. The source font license is in `source/src/FONT-LICENSE.txt` and is copied to `font/OFL.txt`.

The regression baseline is the public rating table in commit 18eb1ae2. The historical table is taken from the [last snapshot before withdrawal](https://github.com/gomokurank/gomokurank.github.io/tree/3cb991b68ab8debda09ff118200f1fc00b58f112). It includes a different field and an incomplete schedule. Do not compare the two rating scales as a trend.

* `source/checks.py` independently replays all plies, including openings. Historical failed attempts have one additional time and evaluation slot. Those slots never enter the graph or move averages. The losing side, clock and unfinished board are checkable. The 13 illegal coordinates are unknown.
* `data/paired.json` gives the rating difference A minus B, lower and upper paired bootstrap endpoints, then wins, draws and losses for A. The first three use the whole league. The last three use only the two engines. Resample all games for each selected opening together. Reverse the interval by negating and exchanging endpoints. Individual intervals are not simultaneous guarantees across 55 pairings.
* The 0–100 trace averages the latest available evaluations after conversion, retaining old values between updates. It is not calibrated. A recorded final result takes precedence.
* `data/audit.json` records current source hashes. These cannot establish the identity of the original season 0 referee, executables or model weights.

## New Linux runs

Run with a dedicated, immutable ENGINE_DIR containing only engine artifacts, models, configuration and compatibility headers. RENJU_REFEREE points to the parent of the renju package. Supply ARENA_BUILD_JSON outside the public tree, keyed by engine ID, each with revision, compiler and command fields. Record immutable revisions and the complete toolchain and flags, including any wrapper adaptations. Keep raw evidence and private paths outside the published site.

    python3 source/arena/arena.py 1 24
    python3 source/collect.py source/arena/games.jsonl source/arena/openings.json "$RENJU_REFEREE"

The collector now requires a complete schedule and the matching run manifest. Only use --legacy on historical records lacking evidence. Archive raw games and the matching run-*.json together. INFO max_memory is a request. VmHWM is a sampled Linux process high-water mark, not a process-tree limit. A crashed process may have no reading. The per-attempt log retains the last MESSAGE, not a full protocol transcript.

## Next season

Before any tuning or games, prepare independently held-out candidates in the same JSON format and run:

    python3 source/freeze.py candidates.json season1.lock.json

Publish the digest before matches and reveal the file afterwards for independent recomputation. This rejects duplicate family IDs and equivalent final opening boards under rotations, reflections and same-color move reordering. It cannot prove that an entrant has never trained on the positions. The proposed longer clock is still a draft. This command does not change season 0 or start a tournament.
