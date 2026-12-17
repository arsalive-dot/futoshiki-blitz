# Futoshiki Blitz — Fastest Inequality Grid Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/arsalive-dot/futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/arsalive-dot/futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the [Futoshiki Blitz: Fastest Inequality Grid Solver](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) bounty on [make.fun](https://make.fun).

`main.py` (Python 3, standard library only) reads a batch of Futoshiki
puzzles — grid size 4–8, given numbers, and inequality clues — from the
single `.in` file in `$MAKEFUN_INPUT_DIR` (default `/input`) and writes
the solved grids to the matching `.out` file in `$MAKEFUN_OUTPUT_DIR`
(default `/output`). Run by hand with no input file present, it reads
stdin and writes stdout instead.

## How it solves

- Each cell's possible values are a bitmask.
- Queue-driven constraint propagation: a decided cell's value leaves its
  row and column, and every inequality trims the smaller cell below the
  larger cell's maximum and the larger cell above the smaller cell's
  minimum, carrying bounds through still-empty cells.
- When propagation stalls, hidden singles (a value that fits in only one
  cell of a row or column) are assigned and propagated.
- Search branches on the undecided cell with the fewest remaining values,
  seeding propagation from just the branched cell.

## License

MIT — see [LICENSE](LICENSE).
