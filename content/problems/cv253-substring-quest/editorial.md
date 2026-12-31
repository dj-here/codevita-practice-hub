# SubString Quest — CodeVita Season 11 Round 2

## Approach
Because any substring of a valid match is also valid, greedy longest-prefix matching at the current cursor `i` is optimal for minimizing the total number of pieces while simultaneously maximizing each leftmost piece. Check `sub in s2 or sub in s2[::-1]`.

## Complexity
- Time: `O(|S1| * |S2|)` worst-case (fast using built-in C substring search).
- Space: `O(|S2|)`.

## Reference Python Solution
```python
import sys

def solve():
    lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    if len(lines) < 2:
        return
    s1, s2 = lines[0], lines[1]
    s2_rev = s2[::-1]

    res = []
    i = 0
    n = len(s1)
    while i < n:
        end = n
        while end > i:
            sub = s1[i:end]
            if sub in s2 or sub in s2_rev:
                break
            end -= 1
        if end == i:
            print("Impossible")
            return
        res.append(s1[i:end])
        i = end
    print("|".join(res))

if __name__ == '__main__':
    solve()
```
