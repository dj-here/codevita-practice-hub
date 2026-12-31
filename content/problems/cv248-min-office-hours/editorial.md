# Min Office Hours — CodeVita Season 12 Round 2

## Approach
Parse 12-hour timestamps to minutes since midnight and sort events chronologically per employee. Validate that every `room*` entry matches an immediate subsequent `exits` of the exact same room name without unclosed or overlapping room visits. Sum valid room intervals per employee and check whether the suspect matches the minimum.

## Complexity
- Time: `O(N log N)`.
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
    logs = defaultdict(list)

    def to_min(tstr):
        tstr = tstr.upper()
        ampm = tstr[-2:]
        hh, mm = map(int, tstr[:-2].split(':'))
        if ampm == 'PM' and hh != 12:
            hh += 12
        if ampm == 'AM' and hh == 12:
            hh = 0
        return hh * 60 + mm

    for i in range(1, N + 1):
        emp, act, loc, tm = lines[i].split()
        logs[int(emp)].append((to_min(tm), act, loc))
    suspect = int(lines[N + 1])

    work = {}
    has_invalid = False
    for emp, evs in logs.items():
        evs.sort(key=lambda x: x[0])
        in_room = None
        enter_t = 0
        total = 0
        bad = False
        for t, act, loc in evs:
            if loc.startswith("room"):
                if act == "enters":
                    if in_room is not None:
                        bad = True
                        break
                    in_room = loc
                    enter_t = t
                elif act == "exits":
                    if in_room != loc:
                        bad = True
                        break
                    total += t - enter_t
                    in_room = None
        if in_room is not None:
            bad = True
        if bad:
            has_invalid = True
        else:
            work[emp] = total

    if has_invalid or suspect not in work:
        print("Cannot be determined")
        return

    min_w = min(work.values())
    print("Yes" if work[suspect] == min_w else "No")

if __name__ == '__main__':
    solve()
```
