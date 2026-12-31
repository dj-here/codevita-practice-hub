# Isha And Nisha — CodeVita Season 13 Round 2

## Approach
Run backtracking DFS from every cell matching `word[0]` (time `T = 1`) through unvisited orthogonal neighbors matching `word[idx]`. Maintain the running count of violated clues at each step `T = idx + 1` and prune branches whose violation count reaches or exceeds the best solution found so far (`branch-and-bound`).

## Complexity
- Time: `O(N * M * 3^L)` worst-case, fast in practice due to character filtering and branch-and-bound pruning.
- Space: `O(N * M + I)`.

## Reference Python Solution
```python
import sys

def solve():
    tokens = sys.stdin.read().split()
    if not tokens:
        return
    it = iter(tokens)
    N = int(next(it))
    M = int(next(it))
    grid = [[next(it) for _ in range(M)] for _ in range(N)]
    I = int(next(it))
    clues = []
    for _ in range(I):
        t = int(next(it))
        x1 = int(next(it)) - 1
        y1 = int(next(it)) - 1
        x2 = int(next(it)) - 1
        y2 = int(next(it)) - 1
        clues.append((t, x1, y1, x2, y2))
    word = next(it)

    clues_by_t = {}
    for t, x1, y1, x2, y2 in clues:
        clues_by_t.setdefault(t, []).append((x1, y1, x2, y2))

    def vio_at(r, c, t):
        cnt = 0
        for x1, y1, x2, y2 in clues_by_t.get(t, ()):
            if x1 <= r <= x2 and y1 <= c <= y2:
                cnt += 1
        return cnt

    visited = [[False] * M for _ in range(N)]
    best = [10**9]
    wlen = len(word)
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))

    def dfs(r, c, idx, vio):
        if vio >= best[0]:
            return
        if idx == wlen:
            best[0] = vio
            return
        ch = word[idx]
        t_next = idx + 1
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < N and 0 <= nc < M and not visited[nr][nc] and grid[nr][nc] == ch:
                visited[nr][nc] = True
                dfs(nr, nc, t_next, vio + vio_at(nr, nc, t_next))
                visited[nr][nc] = False

    for r in range(N):
        for c in range(M):
            if grid[r][c] == word[0]:
                visited[r][c] = True
                dfs(r, c, 1, vio_at(r, c, 1))
                visited[r][c] = False

    if best[0] == 10**9:
        print("Impossible")
    elif best[0] == 0:
        print("All clues are correct")
    else:
        print(best[0])

if __name__ == '__main__':
    solve()
```
