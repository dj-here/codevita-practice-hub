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
