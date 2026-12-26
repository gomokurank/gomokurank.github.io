# Gomoku Rank

A ranking of renju engines with every game published: https://gomokurank.github.io/

The pages at the top level are generated. Edit the files in `source/` and rebuild:

    python3 source/collect.py games.jsonl source/arena/openings.json REFEREE_DIR   # replays and checks every game
    python3 source/build.py .                                                      # writes the site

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
