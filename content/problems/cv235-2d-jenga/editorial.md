# 2D Jenga — CodeVita Season 13 Round 2

## Approach
Build the vertical support DAG (`down` and `downby`, marking floor cells with sentinel `-1`). For each candidate extraction direction `side in {down, up, left, right}`:
1. Enqueue all pieces blocking the target piece along rays in `side`.
2. Propagate via BFS: any removed piece `u` pushes against pieces immediately adjacent in direction `side`, and causes any piece `v` above `u` whose supports are all removed (and falls into target's column span when extracting `down`, or unconditionally for other sides) to also be removed.
3. Sum the unique piece IDs removed and return the minimum.

## Complexity
- Time: `O(N * M)` per direction.
- Space: `O(N * M)`.

## Reference Python Solution
```python
import sys
from collections import deque, defaultdict

def solve():
    toks = list(map(int, sys.stdin.read().split()))
    if not toks:
        return
    it = iter(toks)
    n, m = next(it), next(it)
    grid = [[next(it) for _ in range(m)] for _ in range(n)]
    tid = next(it)

    pieces = {}
    for i in range(n):
        for j in range(m):
            pid = grid[i][j]
            if pid != 0:
                if pid not in pieces:
                    pieces[pid] = {'cells': set(), 'min_c': m, 'max_c': -1}
                pieces[pid]['cells'].add((i, j))
                pieces[pid]['min_c'] = min(pieces[pid]['min_c'], j)
                pieces[pid]['max_c'] = max(pieces[pid]['max_c'], j)

    down = defaultdict(set)
    downby = defaultdict(set)
    for pid, p in pieces.items():
        for r, c in p['cells']:
            if r + 1 < n:
                below = grid[r + 1][c]
                if below != 0 and below != pid:
                    down[below].add(pid)
                    downby[pid].add(below)
        if any(r == n - 1 for r, _ in p['cells']):
            downby[pid].add(-1)

    def cols_intersect(p1, p2):
        return max(pieces[p1]['min_c'], pieces[p2]['min_c']) <= min(pieces[p1]['max_c'], pieces[p2]['max_c'])

    def calc(side):
        removed = set()
        q = deque()
        def add_rem(x):
            if x != 0 and x != tid and x not in removed:
                removed.add(x)
                q.append(x)

        for r, c in pieces[tid]['cells']:
            if side == 'left':
                for k in range(c - 1, -1, -1):
                    add_rem(grid[r][k])
            elif side == 'right':
                for k in range(c + 1, m):
                    add_rem(grid[r][k])
            elif side == 'up':
                for k in range(r - 1, -1, -1):
                    add_rem(grid[k][c])
            elif side == 'down':
                for k in range(r + 1, n):
                    add_rem(grid[k][c])

        while q:
            u = q.popleft()
            for r, c in pieces[u]['cells']:
                nr, nc = r, c
                if side == 'left': nc -= 1
                elif side == 'right': nc += 1
                elif side == 'up': nr -= 1
                elif side == 'down': nr += 1
                if 0 <= nr < n and 0 <= nc < m:
                    nid = grid[nr][nc]
                    if nid != u:
                        add_rem(nid)
            for v in down[u]:
                if v == tid or v in removed:
                    continue
                if not any(s not in removed for s in downby[v]):
                    if side in ('left', 'right', 'up') or cols_intersect(v, tid):
                        add_rem(v)
        return sum(removed)

    best_c, best_s = None, ""
    for side in ("down", "up", "left", "right"):
        c = calc(side)
        if best_c is None or c < best_c:
            best_c, best_s = c, side
    print(f"{best_c} via {best_s}")

if __name__ == '__main__':
    solve()
```
