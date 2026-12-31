# Fun With Clock — CodeVita Season 13 Round 2

## Approach
Process each query sequentially. Try all 12 exact hour-hand positions `nextH = i * 30` and the two matching minute-hand positions `(nextH ± diff) mod 360`. Check both opposing direction pairs (`H CW / M CCW` and `H CCW / M CW`) ensuring `dH + dM <= safe_angular_gap` (so the hands never cross), compute tiered costs, and greedily advance `(curH, curM)` to the minimum-cost state.

## Complexity
- Time: `O(N * 48)`.
- Space: `O(1)`.

## Reference Python Solution
```python
import sys

def solve():
    tokens = sys.stdin.read().split()
    if not tokens:
        return
    it = iter(tokens)
    hm = next(it)
    h, m = map(int, hm.split(':'))
    n = int(next(it))
    a, b = int(next(it)), int(next(it))
    p, q = int(next(it)), int(next(it))
    x, y = int(next(it)), int(next(it))
    queries = [int(next(it)) for _ in range(n)]

    def hand_cost(deg, r1, r2):
        return deg * r1 if deg <= 90 else 90 * r1 + (deg - 90) * r2

    def dist_cw(s, e):
        return (e - s + 360) % 360

    def dist_ccw(s, e):
        return (s - e + 360) % 360

    curH = (h % 12) * 30
    curM = m * 6
    total = 0
    for angle in queries:
        diff = 0 if angle == 360 else angle
        best_cost = None
        bestH = bestM = -1
        for i in range(12):
            nextH = i * 30
            for nextM in ((nextH - diff + 360) % 360, (nextH + diff) % 360):
                # H CW, M CCW
                dH = dist_cw(curH, nextH)
                dM = dist_ccw(curM, nextM)
                safe = 360 if curH == curM else dist_cw(curH, curM)
                if dH + dM <= safe:
                    c = hand_cost(dH, p, q) * a + hand_cost(dM, x, y) * b
                    if best_cost is None or c < best_cost:
                        best_cost, bestH, bestM = c, nextH, nextM
                # H CCW, M CW
                dH = dist_ccw(curH, nextH)
                dM = dist_cw(curM, nextM)
                safe = 360 if curH == curM else dist_ccw(curH, curM)
                if dH + dM <= safe:
                    c = hand_cost(dH, p, q) * b + hand_cost(dM, x, y) * a
                    if best_cost is None or c < best_cost:
                        best_cost, bestH, bestM = c, nextH, nextM
        total += best_cost
        curH, curM = bestH, bestM
    print(total)

if __name__ == '__main__':
    solve()
```
