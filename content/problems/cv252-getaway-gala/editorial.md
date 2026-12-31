# Getaway Gala — CodeVita Season 11 Round 2

## Approach
Simulate Phase 1 by scanning `j` from `1` to `len(S)-1` for the earliest index completing any palindrome substring `S[i..j]` (`i < j`), popping `names[j]` until palindrome-free. Then simulate Josephus cyclic removal `idx = (idx + N - 1) % len(names)` until one name remains.

## Complexity
- Time: `O(K^3)` where `K <= 1000` (instant in practice).
- Space: `O(K)`.

## Reference Python Solution
```python
import sys

def solve():
    lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    if len(lines) < 2:
        return
    names = lines[0].split()
    N = int(lines[1])

    while True:
        initials = ''.join(nm[0].lower() for nm in names)
        found = -1
        for j in range(len(initials)):
            for i in range(j):
                sub = initials[i:j + 1]
                if sub == sub[::-1]:
                    found = j
                    break
            if found != -1:
                break
        if found == -1:
            break
        names.pop(found)

    idx = 0
    while len(names) > 1:
        idx = (idx + N - 1) % len(names)
        names.pop(idx)
    print(names[0])

if __name__ == '__main__':
    solve()
```
