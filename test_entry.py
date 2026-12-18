#!/usr/bin/env python3
"""Local tests for main.py: hand-built mazes plus a brute-force
reference BFS cross-check on random small mazes."""

import os
import random
import subprocess
import sys
import tempfile
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from main import solve_maze  # noqa: E402


def ref(rows):
    """Plain BFS from S; the obvious-correct oracle."""
    r_count, c_count = len(rows), len(rows[0])
    grid = [list(r) for r in rows]
    s = e = None
    for r in range(r_count):
        for c in range(c_count):
            if grid[r][c] == 'S':
                s = (r, c)
            elif grid[r][c] == 'E':
                e = (r, c)
    dist = {s: 0}
    q = deque([s])
    while q:
        r, c = q.popleft()
        if (r, c) == e:
            return dist[(r, c)]
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < r_count and 0 <= nc < c_count \
                    and grid[nr][nc] != '#' and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                q.append((nr, nc))
    return -1


def b(*rows):
    return [r.encode() for r in rows]


CASES = [
    # brief examples
    (b("#####", "#S.E#", "#####"), 2),
    (b("#####", "#S#E#", "#####"), -1),
    (b("#######", "#S....#", "#.###.#", "#...#E#", "#######"), 6),
    # trivial / edges
    (b("SE"), 1),
    (b("S", "E"), 1),
    (b("S.", ".E"), 2),
    (b("S#", "#E"), -1),
    (b("..S", "E.."), 3),
    (b("S..", "###", "E.."), -1),
    (b("S#E"), -1),
    (b("S............................E"), 29),
    # no wall border, wrap-around trap: S end of row, E start of next
    (b("...S", "E..."), 4),  # must not wrap; down then left x3
    (b("S", ".", "#", "E"), -1),
    # E shut inside walls, one door
    (b("#####", "#S#.#", "#.#E#", "#...#", "#####"), 5),
    # 1 x N corridor with a wall
    (b("S..#..E"), -1),
    (b("S.....E"), 6),
    # open grid, Manhattan distance
    (b("S...", "....", "....", "...E"), 6),
]


def main():
    failures = 0
    for rows, want in CASES:
        got = solve_maze(rows)
        if got != want:
            failures += 1
            print(f"FAIL {rows!r}: got {got}, want {want}")
    # random cross-check vs the oracle
    rng = random.Random(20261218)
    for trial in range(400):
        r_count = rng.randint(1, 12)
        c_count = rng.randint(2, 12)
        cells = [(r, c) for r in range(r_count) for c in range(c_count)]
        s, e = rng.sample(cells, 2)
        rows = []
        for r in range(r_count):
            line = []
            for c in range(c_count):
                if (r, c) == s:
                    line.append('S')
                elif (r, c) == e:
                    line.append('E')
                elif rng.random() < 0.3:
                    line.append('#')
                else:
                    line.append('.')
            rows.append(''.join(line))
        brow = b(*rows)
        want = ref(rows)
        got = solve_maze(brow)
        if got != want:
            failures += 1
            print(f"FAIL random trial {trial}: got {got}, want {want}")
            for row in rows:
                print("   ", row)
            if failures > 5:
                break
    print(f"{'ALL PASS' if failures == 0 else f'{failures} FAILURES'}")


if __name__ == '__main__':
    main()
