# InterStellar — CodeVita Season 13 Round 2

## Approach
Precompute every planet's absolute `(x, y)` coordinates for `t = 0..50` via BFS from the root central planet(s), adding each secondary planet's relative square-orbit offset to its primary planet's position at time `t`. Then run BFS over states `(x, y, t)` starting at `(pos[src][0], 0)` allowing 4 cardinal moves or waiting until `(x, y) == pos[dst][t]`.

## Complexity
- Time: `O(N * T + T^3)` with `T <= 50`.
- Space: `O(T^3)`.

## Reference Python Solution
```python
import sys
from collections import deque

def solve():
    tokens = sys.stdin.read().split()
    if not tokens:
        return
    it = iter(tokens)
    N = int(next(it))
    parent = {}
    children = {}
    radius = {}
    nodes = set()
    for _ in range(N):
        sec, pri, r = next(it), next(it), int(next(it))
        parent[sec] = pri
        radius[sec] = r
        children.setdefault(pri, []).append(sec)
        nodes.add(sec)
        nodes.add(pri)
    src, dst = next(it), next(it)
    if src == dst:
        print(0)
        return

    TMAX = 50
    def rel_pos(r, t):
        d = r - 1
        if d <= 0:
            return (0, 0)
        L = 8 * d
        idx = (7 * d + (t % L)) % L
        if idx < 2 * d:
            return (d - idx, -d)
        elif idx < 4 * d:
            k = idx - 2 * d
            return (-d, -d + k)
        elif idx < 6 * d:
            k = idx - 4 * d
            return (-d + k, d)
        else:
            k = idx - 6 * d
            return (d, d - k)

    roots = [u for u in nodes if u not in parent]
    pos = {}
    q = deque(roots)
    for root in roots:
        pos[root] = [(0, 0)] * (TMAX + 1)
    while q:
        u = q.popleft()
        for v in children.get(u, []):
            pos[v] = []
            rv = radius[v]
            for t in range(TMAX + 1):
                dx, dy = rel_pos(rv, t)
                pos[v].append((pos[u][t][0] + dx, pos[u][t][1] + dy))
            q.append(v)

    sx, sy = pos[src][0]
    dq = deque([(sx, sy, 0)])
    visited = {(sx, sy, 0)}
    dst_pos = pos[dst]
    while dq:
        x, y, t = dq.popleft()
        if (x, y) == dst_pos[t]:
            print(t)
            return
        if t == TMAX:
            continue
        nt = t + 1
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1),(0,0)):
            st = (x + dx, y + dy, nt)
            if st not in visited:
                visited.add(st)
                dq.append(st)

if __name__ == '__main__':
    solve()
```
