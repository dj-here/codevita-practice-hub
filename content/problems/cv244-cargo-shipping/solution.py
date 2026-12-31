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
