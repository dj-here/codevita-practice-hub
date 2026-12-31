# Cubemid — CodeVita Season 13 Round 2

## Approach
Model the `S x S x S` 3D cube as an unweighted graph where valid transitions depend on both the current chamber type (`D`, `L`, `R`, `F`, `B`) and matching destination ramps/floors. Run standard BFS from `(sl, sr, sc)` to `(el, er, ec)`.

## Complexity
- Time & Space: `O(S^3)`.

## Reference Python Solution
```python
import sys
from collections import deque

def solve():
    tokens = sys.stdin.read().split()
    if not tokens:
        return
    it = iter(tokens)
    S = int(next(it))
    g = [[list(next(it)) for _ in range(S)] for _ in range(S)]
    sl, sr, sc = int(next(it)), int(next(it)), int(next(it))
    el, er, ec = int(next(it)), int(next(it)), int(next(it))

    def iv(l, r, c):
        return 0 <= l < S and 0 <= r < S and 0 <= c < S and g[l][r][c] != 'E'

    def neighbors(l, r, c):
        res = []
        t = g[l][r][c]
        if t == 'D':
            for nl, nr, nc in ((l,r,c-1),(l,r,c+1),(l-1,r,c),(l+1,r,c)):
                if iv(nl, nr, nc): res.append((nl, nr, nc))
        elif t == 'L':
            for nl, nr, nc in ((l,r-1,c-1),(l,r+1,c+1)):
                if iv(nl, nr, nc): res.append((nl, nr, nc))
        elif t == 'R':
            for nl, nr, nc in ((l,r-1,c+1),(l,r+1,c-1)):
                if iv(nl, nr, nc): res.append((nl, nr, nc))
        elif t == 'F':
            for nl, nr, nc in ((l+1,r+1,c),(l-1,r-1,c)):
                if iv(nl, nr, nc): res.append((nl, nr, nc))
        elif t == 'B':
            for nl, nr, nc in ((l+1,r-1,c),(l-1,r+1,c)):
                if iv(nl, nr, nc): res.append((nl, nr, nc))

        for nl, nr, nc in ((l,r,c-1),(l,r,c+1),(l-1,r,c),(l+1,r,c)):
            if iv(nl, nr, nc) and g[nl][nr][nc] == 'D':
                res.append((nl, nr, nc))
        for nl, nr, nc, ch in (
            (l, r+1, c+1, 'L'), (l, r-1, c-1, 'L'),
            (l, r+1, c-1, 'R'), (l, r-1, c+1, 'R'),
            (l-1, r-1, c, 'F'), (l+1, r+1, c, 'F'),
            (l-1, r+1, c, 'B'), (l+1, r-1, c, 'B')
        ):
            if iv(nl, nr, nc) and g[nl][nr][nc] == ch:
                res.append((nl, nr, nc))
        return res

    if not iv(sl, sr, sc) or not iv(el, er, ec):
        print(-1)
        return

    vis = [[[False]*S for _ in range(S)] for _ in range(S)]
    vis[sl][sr][sc] = True
    q = deque([(sl, sr, sc, 0)])
    while q:
        l, r, c, d = q.popleft()
        if (l, r, c) == (el, er, ec):
            print(d)
            return
        for nl, nr, nc in neighbors(l, r, c):
            if not vis[nl][nr][nc]:
                vis[nl][nr][nc] = True
                q.append((nl, nr, nc, d + 1))
    print(-1)

if __name__ == '__main__':
    solve()
```
