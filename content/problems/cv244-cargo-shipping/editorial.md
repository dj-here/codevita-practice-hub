# Cargo Shipping — CodeVita Season 12 Round 2

## Approach
Invert the edge list into a `child -> parent` map pointing toward `warehouse`. For each item:
1. Walk the unique path of `(parent, child)` hops up to `warehouse`.
2. Check if any junction along the path needs to change its active child and has already hit `K` switches.
3. If blocked, add `cost[i]` without changing junction states; otherwise apply the needed switches.

## Complexity
- Time: `O(G * N)`.
- Space: `O(N)`.

## Reference Python Solution
```python
import sys
from collections import defaultdict

def solve():
    lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    if not lines:
        return
    N = int(lines[0])
    parent = {}
    for i in range(1, N + 1):
        parts = lines[i].split()
        junc = parts[0]
        for ch in parts[1:]:
            parent[ch] = junc
    seq = lines[N + 1].split()
    costs = list(map(int, lines[N + 2].split()))
    K = int(lines[N + 3])

    open_from = {}
    switches = defaultdict(int)
    total = 0

    for gate, cost in zip(seq, costs):
        path = []
        cur = gate
        while cur != "warehouse" and cur in parent:
            p = parent[cur]
            path.append((p, cur))
            cur = p
        if cur != "warehouse":
            total += cost
            continue
        blocked = any(open_from.get(p) != ch and switches[p] >= K for p, ch in path)
        if blocked:
            total += cost
        else:
            for p, ch in path:
                if open_from.get(p) != ch:
                    open_from[p] = ch
                    switches[p] += 1
    print(total)

if __name__ == '__main__':
    solve()
```
