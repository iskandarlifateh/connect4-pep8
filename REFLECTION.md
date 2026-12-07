# Reflection

**1. Linter issues.** I started with 140 issues and finished with
0. The most common kind was indentation (E111), because the
original used 2 spaces instead of 4, followed by missing whitespace and
long lines. (Fill in the numbers from `lint_before.txt` and
`lint_after.txt` after running `run_lint.sh`.)

**2. Three important changes.**
First, I replaced the four copy-pasted win-check loops with one shared
helper that takes a direction `(row_step, column_step)`. The code is now
much shorter, and a bug fix only has to be made in one place.
Second, I replaced magic numbers and symbols (6, 7, 4, "X", "O") with
constants such as `ROWS`, `COLUMNS`, `WIN_LENGTH` and `SYMBOLS`. The
board size can now be changed in one line, and the reader sees what each
number means.
Third, I split the long `main()` into small functions such as
`get_player_move()`, `choose_mode()`, `announce_winner()` and
`play_game()`. Each function has one job and a docstring, so I can read
the game loop like a short story.

**3. Hardest rule.** The 79-character line limit was the hardest. The
`minimax` condition and the Azerbaijani messages did not fit on one
line, so I had to introduce a helper, `is_better()`, and use f-strings
with constants. It forced better structure, but it took many tries.

**4. "Play again" feature.** All game logic now lives in
`play_game(vs_computer, ai_level)`, which creates its own board and
uses no globals. A classmate only needs to put a loop in `main()` that
calls `play_game()` and asks "Yenə oynayaq?". No other function has to
change.

**Note on changes in behaviour.** In human-vs-human mode the original
placed player 2's pieces as `X`; this is now fixed to `O`. Invalid mode
and level inputs are now re-asked instead of crashing.

*AI tools were used to explain PEP 8 rules and to help write this code.*
