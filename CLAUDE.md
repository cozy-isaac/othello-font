# Othello in a font

Two fonts that play through OpenType GSUB rules, plus the demo page in `docs/`. See README.md for the commands. This folder is its own git repo and must work without anything outside it.

## Layout
- `font/othello.py`: the game and search, written as lookups. `DEPTH` in the environment (1 or 2) picks quick or strong. `font/build.py`: drawings, colors, saving. `font/otlib.py`: the assembler, from Connect Four, with two additions: `fwd()` takes a filter, and `multiple()` splits long tables.
- `font/weights.txt`: for each square, the squares it looks at, then the learned scores for six stages of the game.
- `font/solver/`: `engine.h` is the engine the fonts must match. `ref.cpp` plays games for the checker, `match.cpp` measures strength, `explain.cpp` feeds the figure, `train.cpp` and `export.cpp` make the weights.
- `docs/`: static site. The two `.woff2` game fonts there are build outputs that are committed on purpose. `preview.png` (1200×630) is the link preview and README picture: the game `c4d3f3g5g2c2b2a6h2g7e2b6e7c7d7a4f1h4h7g8h5b4b1e1e8b8b7d8g1a3` drawn with the quick font. Its address in the page's `og:image` tag must be a full URL.

## Rules for changes
- "How this works" on the page gives exact figures (steps, rules, symbols, file size). Check them again after changing the rules.
- Keep the demo page free of JavaScript.
- If the search or scoring changes, change `engine.h` and `othello.py` together and run `make test`. There is no acceptable mismatch rate.
- Each version has its own text box and its own game. Do not switch one box between the fonts: the other engine would replay the moves with different answers.
- `make` runs `tools/stamp.py`, which puts each font's fingerprint in its address on the page. Copy the fonts into `docs/` with `make`, not by hand.
- The boards in "How this works" are a real decision by the strong engine after d3. Run `make figure` if the engine changes.
- The text boxes start empty, with the opening board as their placeholder, and ignore clicks so that the cursor stays at the end.
- Before finishing a change, type into the real page in Chrome (`tools/try_page.py`, for both versions).

## How the rules work
- A turn: find your moves, play the typed one, copy the board once for each of the font's moves (and, in the strong font, again for each of your answers), turn the discs on every copy, score, compare, play the winner.
- Every square's glyph knows its position, so rules cannot run off the edge.
- Lines: type 8 rules run right to left, so a signal can ripple left in one pass. That marks each disc whose line right, down or diagonally down ends in the other color. The opposite directions use one rule for each length, 1 to 6.
- Legal squares turn into whole boards (type 2). Blanks are then filled from the board 65 glyphs to the right, which works for any number of copies.
- Scores add up as remainders of 11, 12 and 13, which together give 1,716 levels. Totals must stay between -858 and 857 or they wrap; `ref` prints how many did.
- Comparing totals goes one binary digit at a time, looking both ways.
- A rule that filters what it sees must list a glyph's changed form too. Leaving `WIN` out of one filter once made every move to the left of the winner a winner as well.

## HarfBuzz limits
- A table is rejected past 16,384 subtable visits, counting shared lookups every time they are listed. The quick font uses 16,243 with 44 turns, the strong one 15,960 with 34. A turn costs about 366 or 465.
- Each skipped turn uses up a turn. Past the last one the font says "no turns left". In 1,000 games against weak opponents the longest was 38 turns, and the strong font ran out about once in 1,000.
- Shaping has a budget of max(65,536, 4,096 per character) operations. A match is charged its span, but spans over 255 are free, so `rev()` pads its lookahead to 256. That padding is most of the running time: the way to make this font faster is to have fewer rules fire, not fewer rules.
- Table checking has a budget of 64 times the table's size, so the build adds zero padding. A font over any limit fails silently, as plain letters.
- The last lookup touches every neighboring pair, which stops Chrome reusing old shaping while you type. Keep it last.
