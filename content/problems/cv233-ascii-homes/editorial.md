# Ascii Homes — CodeVita Season 13 Round 2

## Approach
Render each `<length>x<height><direction>` house into relative coordinates `(x, y)` from bottom `y = 0` to top `y = H + L/2 - 1`:
- Base at `y = 0` uses `#` across `[0, L-1]`.
- Walls at `y in [1, H-1]` place left/right wall markers (`@`/`&`, swapped for `L` and `R`).
- Roof rows `r in [0, L/2 - 1]` place `/` at `(r, H+r)` and `\` at `(L-1-r, H+r)`.
- For `U` and `D`, invert `y -> (total_h - 1 - y)` and swap `/` <-> `\`.
Place houses consecutively by advancing `cur_x += L`, then print from `max_y` down to `0` trimming trailing whitespace.

## Complexity
- Time & Space: `O(sum(L) * max(H + L/2))`.

## Reference Python Solution
```python
import sys
from collections import defaultdict

def solve():
    line = sys.stdin.read().strip()
    if not line:
        return
    tokens = line.split()
    canvas = defaultdict(lambda: ' ')
    max_y = -1
    cur_x = 0
    for tok in tokens:
        d = tok[-1]
        L, H = map(int, tok[:-1].split('x'))
        pts = []
        wl, wr = '@', '&'
        if d in ('L', 'R'):
            wl, wr = wr, wl
        for y in range(1, H):
            pts.append((0, y, wl))
            pts.append((L - 1, y, wr))
        for x in range(L):
            pts.append((x, 0, '#'))
        roof_h = L // 2
        for r in range(roof_h):
            y = H + r
            pts.append((r, y, '/'))
            pts.append((L - 1 - r, y, '\\'))
        total_h = H + roof_h
        for x, y, c in pts:
            fy = y
            fc = c
            if d in ('U', 'D'):
                fy = total_h - 1 - y
                if c == '/':
                    fc = '\\'
                elif c == '\\':
                    fc = '/'
            canvas[(fy, cur_x + x)] = fc
            if fy > max_y:
                max_y = fy
        cur_x += L
    out = []
    for y in range(max_y, -1, -1):
        out.append(''.join(canvas[(y, x)] for x in range(cur_x)).rstrip())
    sys.stdout.write('\n'.join(out))

if __name__ == '__main__':
    solve()
```
