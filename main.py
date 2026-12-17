#!/usr/bin/env python3
"""Futoshiki Blitz solver.

Reads a batch of Futoshiki puzzles from the single .in file in
$MAKEFUN_INPUT_DIR (default /input) and writes the solved grids to the
matching .out file in $MAKEFUN_OUTPUT_DIR (default /output).  When no
input file is present it falls back to stdin -> stdout for local checks.

Method: bitmask domains per cell, queue-driven constraint propagation
(singleton values leave their row/column; each inequality trims the
smaller cell below the larger cell's maximum and the larger cell above
the smaller cell's minimum), hidden-single deduction when propagation
stalls, then branching on the cell with the fewest remaining values.
"""
import os
import sys

_cache = {}


def _tables(n):
    t = _cache.get(n)
    if t is None:
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + cc for cc in range(n) if cc != c]
                ps += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(ps))
        units = []
        for r in range(n):
            units.append(tuple(r * n + c for c in range(n)))
        for c in range(n):
            units.append(tuple(r * n + c for r in range(n)))
        t = (tuple(peers), tuple(units), (1 << n) - 1)
        _cache[n] = t
    return t


def _propagate(dom, queue, inq, peers, ineq, full):
    """Shrink domains in place; return False on contradiction."""
    while queue:
        i = queue.pop()
        inq[i] = 0
        d = dom[i]
        if not d:
            return False
        if d & (d - 1) == 0:  # singleton: value leaves row and column
            for p in peers[i]:
                dp = dom[p]
                if dp & d:
                    dp &= ~d
                    if not dp:
                        return False
                    dom[p] = dp
                    if not inq[p]:
                        inq[p] = 1
                        queue.append(p)
        for j, i_smaller in ineq[i]:
            dj = dom[j]
            if i_smaller:  # i < j
                # j must exceed min(i); i must stay below max(j)
                nj = dj & (full ^ ((1 << (d & -d).bit_length()) - 1))
                ni = d & ((1 << (dj.bit_length() - 1)) - 1)
            else:  # j < i
                nj = dj & ((1 << (d.bit_length() - 1)) - 1)
                ni = d & (full ^ ((1 << (dj & -dj).bit_length()) - 1))
            if nj != dj:
                if not nj:
                    return False
                dom[j] = nj
                if not inq[j]:
                    inq[j] = 1
                    queue.append(j)
            if ni != d:
                if not ni:
                    return False
                d = ni
                dom[i] = d
                # The shrink may enable the singleton rule / tighter
                # bounds for the other neighbours: requeue self once.
                if not inq[i]:
                    inq[i] = 1
                    queue.append(i)
    return True


def _hidden_singles(dom, queue, inq, units, n):
    """Assign any value that fits in only one cell of a row/column.

    Returns False on contradiction, True if at least one cell shrank.
    """
    changed = False
    for unit in units:
        for v in range(n):
            bit = 1 << v
            spot = -1
            count = 0
            for cell in unit:
                if dom[cell] & bit:
                    count += 1
                    spot = cell
                    if count > 1:
                        break
            if count == 0:
                return None
            if count == 1 and dom[spot] != bit:
                dom[spot] = bit
                changed = True
                if not inq[spot]:
                    inq[spot] = 1
                    queue.append(spot)
    return changed


def _search(dom, peers, units, ineq, full, n, seed=-1):
    # A child inherits domains already propagated to a fixed point, so
    # only the newly assigned cell needs seeding; the root seeds all.
    if seed < 0:
        queue = list(range(n * n))
        inq = bytearray(b"\x01") * (n * n)
    else:
        queue = [seed]
        inq = bytearray(n * n)
        inq[seed] = 1
    while True:
        if not _propagate(dom, queue, inq, peers, ineq, full):
            return None
        # Pick the undecided cell with the fewest values (MRV).
        best = -1
        best_size = n + 1
        for i, d in enumerate(dom):
            size = d.bit_count()
            if 1 < size < best_size:
                best_size = size
                best = i
                if size == 2:
                    break
        if best < 0:
            return dom  # every cell decided
        hs = _hidden_singles(dom, queue, inq, units, n)
        if hs is None:
            return None
        if hs:
            continue  # propagate the new singletons, then re-pick
        break
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        child = dom[:]
        child[best] = bit
        solved = _search(child, peers, units, ineq, full, n, seed=best)
        if solved is not None:
            return solved
    return None


def solve_puzzle(n, givens, inequalities):
    peers, units, full = _tables(n)
    dom = [full] * (n * n)
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)
    ineq = [[] for _ in range(n * n)]
    for a, b in inequalities:  # value at a < value at b
        ineq[a].append((b, True))
        ineq[b].append((a, False))
    solved = _search(dom, peers, units, ineq, full, n)
    return [d.bit_length() for d in solved]


def solve_batch(data):
    nums = iter(map(int, data.split()))
    try:
        t = next(nums)
    except StopIteration:
        return b""
    out_lines = []
    for _ in range(t):
        n = next(nums)
        k = next(nums)
        givens = [next(nums) for _ in range(n * n)]
        inequalities = []
        for _ in range(k):
            r1 = next(nums); c1 = next(nums); r2 = next(nums); c2 = next(nums)
            inequalities.append((r1 * n + c1, r2 * n + c2))
        grid = solve_puzzle(n, givens, inequalities)
        for r in range(n):
            out_lines.append(" ".join(map(str, grid[r * n:(r + 1) * n])))
    return ("\n".join(out_lines) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    try:
        for entry in sorted(os.listdir(in_dir)):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None
    if name is None:
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.buffer.write(solve_batch(data))
        return
    with open(os.path.join(in_dir, name), "rb") as f:
        result = solve_batch(f.read())
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
        f.write(result)


if __name__ == "__main__":
    main()
