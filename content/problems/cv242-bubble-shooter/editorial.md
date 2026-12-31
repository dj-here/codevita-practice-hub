# Bubble Shooter — CodeVita Season 13 Round 2

## Approach
Simulate the shooter step-by-step on the grid (wall reflections do not increment bounce counter; bubble hits do). On each collision:
1. BFS to remove directly popped bubbles (4-connected same color for cardinal hit; horizontal same color for diagonal hit).
2. Multi-source BFS from the top row `R - 1` downward (`cr - 1`) for any color, and sideways (`cc ± 1`) for matching colors, to mark all still-supported bubbles.
3. Any unmarked bubble drops and adds its color's score to the bonus total.

## Complexity
- Time: `O(K * R * C + steps)`.
- Space: `O(R * C)`.

## Reference Python Solution
```python
import sys
from collections import deque

def solve():
    lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    if not lines:
        return
    R, C = map(int, lines[0].split())
    M = int(lines[1])
    G = [['.' for _ in range(C)] for _ in range(R)]
    for i in range(M):
        row_tokens = lines[2 + i].split()
        for j in range(C):
            G[R - 1 - i][j] = row_tokens[j][0]
    colors = lines[2 + M].split()
    points = list(map(int, lines[3 + M].split()))
    P = {ch[0]: pts for ch, pts in zip(colors, points)}
    N = int(lines[4 + M])
    K = int(lines[5 + M])

    def ok(r, c):
        return 0 <= r < R and 0 <= c < C

    def clr():
        return all(G[r][c] == '.' for r in range(R) for c in range(C))

    def bfs_burst(sr, sc, col, burst_set, is_diag):
        q = deque([(sr, sc)])
        burst_set.add((sr, sc))
        while q:
            ur, uc = q.popleft()
            ds = ((0, 1), (0, -1)) if (is_diag and ur == sr and uc == sc) else ((1, 0), (-1, 0), (0, 1), (0, -1))
            for dr, dc in ds:
                nr, nc = ur + dr, uc + dc
                if ok(nr, nc) and G[nr][nc] == col and (nr, nc) not in burst_set:
                    burst_set.add((nr, nc))
                    q.append((nr, nc))

    total_bonus = 0

    def proc(hits, is_diag):
        nonlocal total_bonus
        burst_set = set()
        for hr, hc in hits:
            if G[hr][hc] != '.':
                bfs_burst(hr, hc, G[hr][hc], burst_set, is_diag)
        for br, bc in burst_set:
            G[br][bc] = '.'
        supported = set()
        q = deque()
        for j in range(C):
            if G[R - 1][j] != '.':
                supported.add((R - 1, j))
                q.append((R - 1, j))
        while q:
            cr, cc = q.popleft()
            col = G[cr][cc]
            # Lower bubble depends on upper bubble regardless of color
            if ok(cr - 1, cc) and G[cr - 1][cc] != '.' and (cr - 1, cc) not in supported:
                supported.add((cr - 1, cc))
                q.append((cr - 1, cc))
            # Horizontal neighbors depend only if same color
            for nc in (cc - 1, cc + 1):
                if ok(cr, nc) and G[cr][nc] == col and (cr, nc) not in supported:
                    supported.add((cr, nc))
                    q.append((cr, nc))
        for i in range(R):
            for j in range(C):
                if G[i][j] != '.' and (i, j) not in supported:
                    total_bonus += P.get(G[i][j], 0)
                    G[i][j] = '.'

    r, c, dr, dc = 0, N, 1, -1
    bounces = 0
    steps = 0
    while bounces < K and steps < 10000:
        if clr():
            break
        nr, nc = r + dr, c + dc
        if nr < 0 or nr >= R or nc < 0 or nc >= C:
            if nr < 0 or nr >= R: dr = -dr
            if nc < 0 or nc >= C: dc = -dc
            nr, nc = r + dr, c + dc
        hits = []
        v = ok(r + dr, c) and G[r + dr][c] != '.'
        hz = ok(r, c + dc) and G[r][c + dc] != '.'
        if v: hits.append((r + dr, c))
        if hz: hits.append((r, c + dc))
        if v or hz:
            bounces += 1
            proc(hits, False)
            steps = 0
            if v and hz:
                dr, dc = -dr, -dc
            else:
                if v: dr = -dr
                if hz: dc = -dc
            continue
        if ok(nr, nc) and G[nr][nc] != '.':
            bounces += 1
            proc([(nr, nc)], True)
            steps = 0
            dr, dc = -dr, -dc
            continue
        r, c = nr, nc
        steps += 1
    print(total_bonus)

if __name__ == '__main__':
    solve()
```
