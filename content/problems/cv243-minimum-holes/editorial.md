# Minimum Holes — CodeVita Season 13 Round 2

## Approach
1. Mark all unit grid edges blocked by vertical (`wallv`) and horizontal (`wallh`) partition segments.
2. Flood-fill cells to extract connected regions `0..R-1`. Each region must equal `(max_x - min_x + 1) * (max_y - min_y + 1)` in area, and no internal wall segment may have the same region on both sides; otherwise print `Invalid`.
3. Build the region adjacency graph where an edge connects two distinct regions sharing a wall. One hole covers up to 2 adjacent regions (an edge), so covering all `R` regions with minimum holes equals an **Edge Cover**: `R - max_matching(G)`.
4. Because general planar region graphs can contain odd cycles (e.g. pinwheels), compute exact maximum unweighted matching using **Edmonds' Blossom Algorithm**.

## Complexity
- Time: `O(n * m + R^3)`.
- Space: `O(n * m + R^2)`.

## Reference Python Solution
```python
import sys
from collections import deque

def solve():
    toks = list(map(int, sys.stdin.read().split()))
    if not toks:
        return
    it = iter(toks)
    n, m = next(it), next(it)
    N = next(it)
    wallv = [[False]*(m+1) for _ in range(n+1)]
    wallh = [[False]*(m+1) for _ in range(n+1)]
    for _ in range(N):
        x1, y1, x2, y2 = next(it), next(it), next(it), next(it)
        if x1 == x2:
            for y in range(min(y1, y2), max(y1, y2)):
                if 0 < x1 <= n and 0 <= y < m:
                    wallv[x1][y] = True
        else:
            for x in range(min(x1, x2), max(x1, x2)):
                if 0 < y1 <= m and 0 <= x < n:
                    wallh[x][y1] = True

    rmap = [[-1]*m for _ in range(n)]
    regions = []
    rcnt = 0
    for y in range(m):
        for x in range(n):
            if rmap[x][y] == -1:
                min_x = max_x = x
                min_y = max_y = y
                cnt = 0
                q = deque([(x, y)])
                rmap[x][y] = rcnt
                while q:
                    cx, cy = q.popleft()
                    cnt += 1
                    min_x = min(min_x, cx); max_x = max(max_x, cx)
                    min_y = min(min_y, cy); max_y = max(max_y, cy)
                    if cx > 0 and not wallv[cx][cy] and rmap[cx-1][cy] == -1:
                        rmap[cx-1][cy] = rcnt; q.append((cx-1, cy))
                    if cx < n-1 and not wallv[cx+1][cy] and rmap[cx+1][cy] == -1:
                        rmap[cx+1][cy] = rcnt; q.append((cx+1, cy))
                    if cy > 0 and not wallh[cx][cy] and rmap[cx][cy-1] == -1:
                        rmap[cx][cy-1] = rcnt; q.append((cx, cy-1))
                    if cy < m-1 and not wallh[cx][cy+1] and rmap[cx][cy+1] == -1:
                        rmap[cx][cy+1] = rcnt; q.append((cx, cy+1))
                regions.append((min_x, max_x, min_y, max_y, cnt))
                rcnt += 1

    for min_x, max_x, min_y, max_y, cnt in regions:
        if cnt != (max_x - min_x + 1) * (max_y - min_y + 1):
            print("Invalid")
            return
    for x in range(1, n):
        for y in range(m):
            if wallv[x][y] and rmap[x-1][y] == rmap[x][y]:
                print("Invalid")
                return
    for y in range(1, m):
        for x in range(n):
            if wallh[x][y] and rmap[x][y-1] == rmap[x][y]:
                print("Invalid")
                return

    adj = [set() for _ in range(rcnt)]
    for x in range(1, n):
        for y in range(m):
            if wallv[x][y]:
                u, v = rmap[x-1][y], rmap[x][y]
                if u != v:
                    adj[u].add(v); adj[v].add(u)
    for y in range(1, m):
        for x in range(n):
            if wallh[x][y]:
                u, v = rmap[x][y-1], rmap[x][y]
                if u != v:
                    adj[u].add(v); adj[v].add(u)

    match = [-1] * rcnt
    def lca(a, b, base, p):
        used = [False] * rcnt
        while True:
            a = base[a]
            used[a] = True
            if match[a] == -1: break
            a = p[match[a]]
        while True:
            b = base[b]
            if used[b]: return b
            b = p[match[b]]

    def mark_path(v, b, children, base, p, blossom):
        while base[v] != b:
            blossom[base[v]] = blossom[base[match[v]]] = True
            p[v] = children
            children = match[v]
            v = p[match[v]]

    def find_path(root):
        used = [False] * rcnt
        p = [-1] * rcnt
        base = list(range(rcnt))
        used[root] = True
        q = deque([root])
        while q:
            v = q.popleft()
            for to in adj[v]:
                if base[v] == base[to] or match[v] == to: continue
                if to == root or (match[to] != -1 and p[match[to]] != -1):
                    curbase = lca(v, to, base, p)
                    blossom = [False] * rcnt
                    mark_path(v, curbase, to, base, p, blossom)
                    mark_path(to, curbase, v, base, p, blossom)
                    for i in range(rcnt):
                        if blossom[base[i]]:
                            base[i] = curbase
                            if not used[i]:
                                used[i] = True
                                q.append(i)
                elif p[to] == -1:
                    p[to] = v
                    if match[to] == -1: return to, p
                    to2 = match[to]
                    used[to2] = True
                    q.append(to2)
        return -1, p

    for i in range(rcnt):
        if match[i] == -1:
            v, p = find_path(i)
            while v != -1:
                pv = p[v]
                ppv = match[pv]
                match[v] = pv
                match[pv] = v
                v = ppv

    m_edges = sum(1 for x in match if x != -1) // 2
    print(rcnt - m_edges)

if __name__ == '__main__':
    solve()
```
