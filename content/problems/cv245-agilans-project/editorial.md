# Agilan's Project — CodeVita Season 12 Round 2

## Approach
With `N <= 104`, brute-forcing every `(instruction_index, replacement_turn)` pair takes at most `3 * N` simulations of length `N` (`~32,000` operations total), finding the exact mismatched instruction and replacement turn cleanly.

## Complexity
- Time: `O(N^2)`.
- Space: `O(N)`.

## Reference Python Solution
```python
import sys

def solve():
    lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    if not lines:
        return
    N = int(lines[0])
    instrs = []
    for i in range(1, N + 1):
        t, d = lines[i].split()
        instrs.append((t, int(d)))
    ax, ay = map(int, lines[N + 1].split())
    rx, ry = map(int, lines[N + 2].split())

    dirs = ((0, 1), (1, 0), (0, -1), (-1, 0))  # N, E, S, W
    turn_delta = {"straight": 0, "right": 1, "back": 2, "left": 3}
    turns = ("left", "right", "straight", "back")

    for mod_idx in range(N):
        orig_turn, orig_dist = instrs[mod_idx]
        for cand_turn in turns:
            if cand_turn == orig_turn:
                continue
            x, y, h = ax, ay, 0
            for idx, (t, d) in enumerate(instrs):
                tu = cand_turn if idx == mod_idx else t
                h = (h + turn_delta[tu]) % 4
                x += dirs[h][0] * d
                y += dirs[h][1] * d
            if (x, y) == (rx, ry):
                print("Yes")
                print(f"{orig_turn} {orig_dist}")
                print(f"{cand_turn} {orig_dist}")
                return
    print("No")

if __name__ == '__main__':
    solve()
```
