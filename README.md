# Shortest Path Blitz Solver

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/mellow-beacon-37/shortest-path-20261209/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/mellow-beacon-37/shortest-path-20261209/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Entry for the make.fun bounty **"Shortest Path Blitz: Fastest Solver Wins"** (`u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6`).

A fast Python 3.13 program that answers single-source shortest path queries on large sparse directed graphs with non-negative integer edge weights. A case arrives on standard input: one line with `N M Q`, then `M` lines `u v w` (directed edge u→v with weight w), then `Q` lines `s t` (one query each). For every query it writes one line with the exact minimum total weight from `s` to `t`, or `-1` when `t` is unreachable.

## How it is fast

- **Fast input:** one `sys.stdin.buffer.read().split()` + `map(int, ...)` parse.
- **CSR adjacency** built by counting sort, for both the forward and the reverse graph.
- **Query grouping:** queries are grouped by source (identical `(s, t)` pairs deduplicated); when distinct targets are fewer than distinct sources, the search runs on the reversed graph grouped by target instead — whichever side is smaller.
- **Bucket-dict Dijkstra:** a dict maps a distance value to the list of nodes at that distance, and a heap holds only the distinct distance values. This avoids one heap push per relaxation (the dominant cost of plain `heapq` Dijkstra on sparse graphs) while handling arbitrary non-negative weights, including 0. Each per-source run stops early as soon as all of its targets are settled.
- **Node numbering:** auto-detected — if any node id equals `N` the ids are 1-based and shifted to 0-based; otherwise 0-based.

Edge cases handled: `s == t` → `0`, `M == 0`, unreachable → `-1`, duplicate edges, self-loops, zero weights, weights up to 1e9+ (Python ints, no 32-bit overflow).

## Run it

```bash
python3 main.py < case.txt
```

Stdlib only — no third-party packages.

## Verify

`baseline.py` (plain grouped `heapq` Dijkstra) and `reference.py` (independent per-query Dijkstra) live in the build workspace, not in this repo. Correctness was checked against the reference on 249 random + targeted cases (small graphs, 0/1-based ids, zero and huge weights, disconnected graphs, self-loops, duplicate edges, `N=1`, `M=0`, `s==t`) — all exact matches, all deterministic across repeated runs. See `BUILD-REPORT.md` in the build workspace for the benchmark table.

---
ref 7yd20ms9
