# Othello.ttf

A font that plays Othello. Type squares, such as `d3c5`, and the font draws the board, turns the discs and answers. It does this with ordinary OpenType rules (GSUB). The demo page has no JavaScript.

**[Play it in your browser](https://cozy-isaac.github.io/othello-font/)**

[![An Othello board drawn by the font, full of black and white discs, with the words: the font wins](docs/preview.png)](https://cozy-isaac.github.io/othello-font/)

There are two fonts with the same rules and drawings:

| | Quick (`Othello.woff2`) | Strong (`OthelloStrong.woff2`) |
|---|---|---|
| Looks ahead | 1 move | 2 moves |
| Wins against "take the most discs" | 87% | 99% |
| Wins against a 2-move search | 81% | 94% |
| Wins against a 4-move search | 55% | 68% |
| Time for a keystroke 30 moves in, on a desktop computer | about 0.25 s | about 2 s |

The search opponents score a board by simple hand-written rules: corners, edges and number of moves. `make strength` measures the win rates again, over 1,000 games each.

## Use it
Set a text box in one of the fonts and turn on the feature `ss01`, or start the text with the word `othello`. You are black and go first. Spaces between moves are fine.

## Build it
```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
make PY=$PWD/.venv/bin/python
make test PY=$PWD/.venv/bin/python    # full games against a separate C++ engine
make serve                              # the page, on port 8000
```

`font/solver/train.cpp` learned the scores in `font/weights.txt` from three million games of self-play. `font/solver/export.cpp` writes that file.

<!--more-->
## More fonts like this
- [ConnectFour.ttf](https://cozy-isaac.github.io/connect-four-font/): plays Connect Four
- [Garden.ttf](https://cozy-isaac.github.io/garden-font/): turns writing into a garden
- [Minesweeper.ttf](https://cozy-isaac.github.io/minesweeper-font/): turns words into minefields
- [Life.ttf](https://cozy-isaac.github.io/life-font/): brings your words to life
- [Chess.ttf](https://cozy-isaac.github.io/chess-font/): plays chess, as well as you like
- [Broadside.ttf](https://cozy-isaac.github.io/broadside-font/): sinks battleships
<!--/more-->

## License and credits
The code is under the [MIT License](LICENSE). The fonts it builds on keep their own licenses. The letters come from DejaVu Sans Mono; see `third_party/dejavu/LICENSE.txt`. The page's text is set in Rubik, under the SIL Open Font License; see `docs/Rubik-OFL.txt`.
