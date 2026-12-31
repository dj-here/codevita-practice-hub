# Maximum Strength — CodeVita Season 12 Round 2

## Approach
Run bi-criteria Dijkstra ordered by `(total_time, -remaining_strength)`. Because states pop in non-decreasing order of `total_time`, any state arriving at `(r, c)` later with `strength <= max_s[r][c]` is strictly dominated by an earlier faster-or-equal and stronger-or-equal visit and can be pruned.

## Complexity
- Time: `O(N * M * K_distinct)` bounded cleanly by dominance pruning.
- Space: `O(N * M)`.

## Reference Python Solution
```python
import sys
import heapq

def solve():
    tokens = sys.stdin.read().split()
    if not tokens:
        return
    it = iter(tokens)
    N, M = int(next(it)), int(next(it))
    shark = []
    sr = sc = dr = dc = 0
    for i in range(N):
        row = []
        for j in range(M):
            v = next(it)
            if v == 'S':
                sr, sc = i, j
                row.append(0)
            elif v == 'D':
                dr, dc = i, j
                row.append(0)
            else:
                row.append(int(v))
        shark.append(row)
    tm = [[int(next(it)) for _ in range(M)] for _ in range(N)]
    K = int(next(it))

    pq = [(0, -K, sr, sc)]
    max_s = [[-1] * M for _ in range(N)]
    while pq:
        t, neg_s, r, c = heapq.heappop(pq)
        s = -neg_s
        if r == dr and c == dc:
            print(f"{t} {s}")
            return
        if s <= max_s[r][c]:
            continue
        max_s[r][c] = s
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < N and 0 <= nc < M:
                ns = s - 1 - shark[nr][nc]
                if ns >= 0 and ns > max_s[nr][nc]:
                    heapq.heappush(pq, (t + tm[nr][nc], -ns, nr, nc))
    print("Not Possible")

if __name__ == '__main__':
    solve()
```
