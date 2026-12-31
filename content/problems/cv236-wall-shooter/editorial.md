# Wall Shooter — CodeVita Season 13 Round 2

## Approach
Binary search on the maximum allowed paddle movement `limit` between catches. For a fixed `limit`, run a BFS over reachable catch states `(score, ball_x, dx, paddle_center)`, transitioning to all valid next paddle positions within `[paddle_center - limit, paddle_center + limit]` that keep the paddle inside `[x1 + N/2, x2 - N/2]` and cover `ball_x`, then deterministically simulate the ball trajectory until it reaches `K` bounces or returns to `y1`.

## Complexity
- Time: `O(log(max(X2, Y2)) * States * N * (X2 + Y2))` where `States <= (K + 3) * (X2 - X1) * 2 * (X2 - X1)`.
- Space: `O(States)`.

## Reference Python Solution
```python
import sys
from collections import deque

def solve():
    toks = list(map(int, sys.stdin.read().split()))
    if not toks:
        return
    it = iter(toks)
    k = next(it)
    startX, startY = next(it), next(it)
    n = next(it)
    X1, Y1, X2, Y2 = next(it), next(it), next(it), next(it)

    def sim(x, y, dx, dy, cur):
        cx, cy, cdx, cdy, score = x, y, dx, dy, cur
        while True:
            if score >= k and cy > Y1:
                return True, 0, 0, score
            nx, ny = cx + cdx, cy + cdy
            hl = nx <= X1
            hr = nx >= X2
            ht = ny >= Y2
            hb = ny <= Y1
            if (hl or hr) and (ht or hb):
                if ht:
                    score += 2
                    cdx, cdy = -cdx, -cdy
                    cx, cy = nx, ny
                    continue
                if hb:
                    score += 1
                    return False, nx, cdx, score
            if ht:
                score += 1
                cdy = -cdy
                cx, cy = nx, ny
                continue
            if hl or hr:
                score += 1
                cdx = -cdx
                cx, cy = nx, ny
                continue
            if hb:
                return False, nx, cdx, score
            cx, cy = nx, ny

    def check(limit):
        succ, bx, dx, score = sim(startX, startY, -1, 1, 0)
        if succ:
            return True
        score = min(score, k + 2)
        visited = set()
        start_state = (score, bx, dx, startX)
        visited.add(start_state)
        q = deque([start_state])
        while q:
            sc_u, bx_u, dx_u, pc_u = q.popleft()
            stc = max(X1 + n // 2, pc_u - limit, bx_u - n // 2)
            edc = min(X2 - n // 2, pc_u + limit, bx_u + n // 2)
            if stc > edc:
                continue
            if sc_u >= k:
                return True
            for nc in range(stc, edc + 1):
                ndx = dx_u
                if bx_u == nc - n // 2:
                    ndx = -1
                elif bx_u == nc + n // 2:
                    ndx = 1
                nsucc, nbx, n_dx, nsc = sim(bx_u, Y1, ndx, 1, sc_u)
                if nsucc:
                    return True
                nsc = min(nsc, k + 2)
                st = (nsc, nbx, n_dx, nc)
                if st not in visited:
                    visited.add(st)
                    q.append(st)
        return False

    lo, hi = 0, max(X2, Y2) * 2
    ans = hi
    while lo <= hi:
        mid = (lo + hi) // 2
        if check(mid):
            ans = mid
            hi = mid - 1
        else:
            lo = mid + 1
    print(ans)

if __name__ == '__main__':
    solve()
```
