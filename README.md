# Futoshiki Blitz — Fastest Inequality Grid Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/adithyafarhan182-bot/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989-repo/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/adithyafarhan182-bot/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989-repo/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun bounty
[Futoshiki Blitz: Fastest Inequality Grid Solver](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989):
solve batches of Futoshiki puzzles (Latin squares with inequality clues,
grid sizes 4×4 to 8×8) as fast as possible in pure Python 3.13.

New to make.fun? Join with referral
[mgwpv082](https://make.fun/r/mgwpv082).

## How it works

Each cell's possible values are a bitmask. A work stack of cells whose
domain just shrank drives propagation to a fixed point:

- a cell reduced to one value removes that value from its row and column;
- for an inequality `a < b`, `b` keeps only values above the smallest
  value left in `a`, and `a` keeps only values below the largest in `b`,
  so bounds travel through empty cells and along inequality chains;
- hidden singles (a value that fits in one cell of a row or column) and
  naked pairs (two cells of a row or column holding the same two values)
  are applied in the same fixed-point loop.

Search then branches on the open cell with the fewest values left
(ties broken by inequality degree), trying the largest value first —
the most constrained by inequalities pointing up — and copies the small
domain list per branch. Input is parsed from bytes in one pass and the
answer is written in a single write.

## Run

The grader runs `python3 -P -s main.py`; the program reads the single
batch file in `$MAKEFUN_INPUT_DIR` (fallback `/input`) and writes the
solved grids to `$MAKEFUN_OUTPUT_DIR` (fallback `/output`) under the
same stem with a `.out` suffix.
