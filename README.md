# connect4-pep8

A terminal Connect 4 game, published in two versions to show how
readable code is made:

- `connect4_original.py` - the first working version, unchanged.
- `connect4.py` - the same game refactored to follow PEP 8: named
  constants, small single-purpose functions, docstrings, type hints and
  input validation.
- `lint_before.txt` / `lint_after.txt` - `flake8` reports for both files.
- `REFLECTION.md` - what changed and why.

## How to run

Requires Python 3.9 or newer. No third-party packages are needed.

    python connect4.py

Choose a mode: 1 for human vs human, 2 for human vs computer. Against
the computer pick a level: 1 easy (random), 2 medium (win/block rules),
3 hard (minimax with alpha-beta pruning, depth 4). Enter a column number
from 0 to 6 on your turn. Player 1 is `X`, player 2 / computer is `O`.

## Check the style

    pip install flake8
    flake8 connect4.py

The refactored file should report no issues.
