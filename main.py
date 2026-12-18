#!/usr/bin/env python3
"""Fastest Python 3.13 Maze Shortest-Path Solver.

Reads every maze from the single file in the input directory
($MAKEFUN_INPUT_DIR, default /input) and writes one answer line per
maze, in order, to the output directory ($MAKEFUN_OUTPUT_DIR,
default /output).  Mazes are separated by exactly one blank line.

Algorithm: bidirectional breadth-first search, one level at a time,
over a byte grid padded with a one-cell wall border so neighbour
checks never need bounds tests.  The smaller frontier is expanded
each step, which keeps the explored area close to the theoretical
minimum for open grids and perfect mazes alike.  Stdlib only.
"""

import os
import sys
from array import array

WALL = 35  # ord('#')
START = 83  # ord('S')
EXIT = 69  # ord('E')


def solve_maze(rows):
    """Return the fewest moves from S to E, or -1 if unreachable."""
    r_count = len(rows)
    c_count = len(rows[0])
    width = c_count + 2

    # Padded grid: wall border all round, rows copied in.
    grid = bytearray(b'#' * (width * (r_count + 2)))
    start = -1
    end = -1
    for r, row in enumerate(rows):
        base = (r + 1) * width + 1
        grid[base:base + c_count] = row
        s = row.find(b'S')
        if s >= 0:
            start = base + s
        e = row.find(b'E')
        if e >= 0:
            end = base + e

    # S next to E: the answer is 1.
    if (start + 1 == end or start - 1 == end
            or start + width == end or start - width == end):
        return 1

    n = len(grid)
    dist_f = array('i', [-1]) * n
    dist_b = array('i', [-1]) * n
    dist_f[start] = 0
    dist_b[end] = 0

    # Hot-loop locals: attribute/global lookups cost real time here.
    g = grid
    df = dist_f
    db = dist_b
    w = width
    wall = WALL

    front_f = [start]
    front_b = [end]
    depth_f = 0
    depth_b = 0
    best = -1

    while front_f and front_b:
        if len(front_f) <= len(front_b):
            nxt = []
            depth_f += 1
            for cell in front_f:
                for nb in (cell - 1, cell + 1, cell - w, cell + w):
                    if g[nb] == wall or df[nb] != -1:
                        continue
                    df[nb] = depth_f
                    if db[nb] != -1:
                        total = depth_f + db[nb]
                        if best == -1 or total < best:
                            best = total
                    else:
                        nxt.append(nb)
            front_f = nxt
            if best != -1 and depth_f + depth_b >= best:
                return best
        else:
            nxt = []
            depth_b += 1
            for cell in front_b:
                for nb in (cell - 1, cell + 1, cell - w, cell + w):
                    if g[nb] == wall or db[nb] != -1:
                        continue
                    db[nb] = depth_b
                    if df[nb] != -1:
                        total = depth_b + df[nb]
                        if best == -1 or total < best:
                            best = total
                    else:
                        nxt.append(nb)
            front_b = nxt
            if best != -1 and depth_f + depth_b >= best:
                return best

    return best


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    names = os.listdir(in_dir)
    in_path = os.path.join(in_dir, names[0])
    with open(in_path, 'rb') as fh:
        data = fh.read()
    out_name = os.path.splitext(names[0])[0] + '.out'
    out_path = os.path.join(out_dir, out_name)

    answers = []
    for chunk in data.split(b'\n\n'):
        rows = chunk.split(b'\n')
        if rows and rows[-1] == b'':
            rows.pop()
        if not rows:
            continue
        answers.append(str(solve_maze(rows)))

    with open(out_path, 'w', encoding='ascii') as fh:
        fh.write('\n'.join(answers))
        fh.write('\n')


if __name__ == '__main__':
    main()
