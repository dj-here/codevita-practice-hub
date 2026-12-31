# Clash of Clans — CodeVita Season 11 Round 2

## Approach
Group troops by category `C[i]` and run **Multiple-Choice (Grouped) 0/1 Knapsack** DP over barrack capacity `0..B` so at most one troop per group is selected.

## Complexity
- Time: `O(N * B)`.
- Space: `O(B)`.

## Reference Python Solution
```python
import sys
from collections import defaultdict

def solve():
    lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    if len(lines) < 4:
        return
    D = list(map(int, lines[0].split()))
    S = list(map(int, lines[1].split()))
    C = list(map(int, lines[2].split()))
    B = int(lines[3])

    groups = defaultdict(list)
    for d, s, c in zip(D, S, C):
        groups[c].append((s, d))

    dp = [0] * (B + 1)
    for items in groups.values():
        ndp = dp[:]
        for s, d in items:
            for cap in range(s, B + 1):
                if dp[cap - s] + d > ndp[cap]:
                    ndp[cap] = dp[cap - s] + d
        dp = ndp
    print(max(dp))

if __name__ == '__main__':
    solve()
```
