# Chess Key — CodeVita Season 12 Round 2

## Approach
Perform breadth-first level expansion for `d` plies using a `set` of canonical board states at each depth. On each ply, slide each piece along its legal rays until hitting a board boundary or another occupied square.

## Complexity
- Time: `O(d * |States_d| * 28)`.
- Space: `O(|States_d|)`.

## Reference Python Solution
```python
import sys

def solve():
    lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    if len(lines) < 2:
        return
    tokens = lines[0].split()
    d = int(lines[1])
    init = tuple(sorted((t[0], ord(t[1]) - 65, int(t[2]) - 1) for t in tokens))

    dirs_r = ((1, 0), (-1, 0), (0, 1), (0, -1))
    dirs_b = ((1, 1), (1, -1), (-1, 1), (-1, -1))
    dirs_q = dirs_r + dirs_b

    def next_states(state):
        occ = {(c, r) for _, c, r in state}
        res = []
        for i, (tp, c, r) in enumerate(state):
            dirs = dirs_q if tp == 'Q' else (dirs_r if tp == 'R' else dirs_b)
            for dc, dr in dirs:
                nc, nr = c + dc, r + dr
                while 0 <= nc < 8 and 0 <= nr < 8:
                    if (nc, nr) in occ:
                        break
                    ns = list(state)
                    ns[i] = (tp, nc, nr)
                    res.append(tuple(sorted(ns)))
                    nc += dc
                    nr += dr
        return res

    cur = {init}
    for _ in range(d):
        nxt = set()
        for s in cur:
            nxt.update(next_states(s))
        cur = nxt
    print(len(cur))

if __name__ == '__main__':
    solve()
```
