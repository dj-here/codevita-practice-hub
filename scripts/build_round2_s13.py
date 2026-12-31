import json
import os
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBLEMS_DIR = os.path.join(REPO_ROOT, "content", "problems")


# ==============================================================================
# VERIFIED SEASON 13 ROUND 2 REFERENCE SOLUTIONS (PYTHON 3)
# ==============================================================================

SOL_ASCII_HOMES = r'''import sys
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
'''

SOL_ISHA_AND_NISHA = r'''import sys

def solve():
    tokens = sys.stdin.read().split()
    if not tokens:
        return
    it = iter(tokens)
    N = int(next(it))
    M = int(next(it))
    grid = [[next(it) for _ in range(M)] for _ in range(N)]
    I = int(next(it))
    clues = []
    for _ in range(I):
        t = int(next(it))
        x1 = int(next(it)) - 1
        y1 = int(next(it)) - 1
        x2 = int(next(it)) - 1
        y2 = int(next(it)) - 1
        clues.append((t, x1, y1, x2, y2))
    word = next(it)

    clues_by_t = {}
    for t, x1, y1, x2, y2 in clues:
        clues_by_t.setdefault(t, []).append((x1, y1, x2, y2))

    def vio_at(r, c, t):
        cnt = 0
        for x1, y1, x2, y2 in clues_by_t.get(t, ()):
            if x1 <= r <= x2 and y1 <= c <= y2:
                cnt += 1
        return cnt

    visited = [[False] * M for _ in range(N)]
    best = [10**9]
    wlen = len(word)
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))

    def dfs(r, c, idx, vio):
        if vio >= best[0]:
            return
        if idx == wlen:
            best[0] = vio
            return
        ch = word[idx]
        t_next = idx + 1
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < N and 0 <= nc < M and not visited[nr][nc] and grid[nr][nc] == ch:
                visited[nr][nc] = True
                dfs(nr, nc, t_next, vio + vio_at(nr, nc, t_next))
                visited[nr][nc] = False

    for r in range(N):
        for c in range(M):
            if grid[r][c] == word[0]:
                visited[r][c] = True
                dfs(r, c, 1, vio_at(r, c, 1))
                visited[r][c] = False

    if best[0] == 10**9:
        print("Impossible")
    elif best[0] == 0:
        print("All clues are correct")
    else:
        print(best[0])

if __name__ == '__main__':
    solve()
'''

SOL_2D_JENGA = r'''import sys
from collections import deque, defaultdict

def solve():
    toks = list(map(int, sys.stdin.read().split()))
    if not toks:
        return
    it = iter(toks)
    n, m = next(it), next(it)
    grid = [[next(it) for _ in range(m)] for _ in range(n)]
    tid = next(it)

    pieces = {}
    for i in range(n):
        for j in range(m):
            pid = grid[i][j]
            if pid != 0:
                if pid not in pieces:
                    pieces[pid] = {'cells': set(), 'min_c': m, 'max_c': -1}
                pieces[pid]['cells'].add((i, j))
                pieces[pid]['min_c'] = min(pieces[pid]['min_c'], j)
                pieces[pid]['max_c'] = max(pieces[pid]['max_c'], j)

    down = defaultdict(set)
    downby = defaultdict(set)
    for pid, p in pieces.items():
        for r, c in p['cells']:
            if r + 1 < n:
                below = grid[r + 1][c]
                if below != 0 and below != pid:
                    down[below].add(pid)
                    downby[pid].add(below)
        if any(r == n - 1 for r, _ in p['cells']):
            downby[pid].add(-1)

    def cols_intersect(p1, p2):
        return max(pieces[p1]['min_c'], pieces[p2]['min_c']) <= min(pieces[p1]['max_c'], pieces[p2]['max_c'])

    def calc(side):
        removed = set()
        q = deque()
        def add_rem(x):
            if x != 0 and x != tid and x not in removed:
                removed.add(x)
                q.append(x)

        for r, c in pieces[tid]['cells']:
            if side == 'left':
                for k in range(c - 1, -1, -1):
                    add_rem(grid[r][k])
            elif side == 'right':
                for k in range(c + 1, m):
                    add_rem(grid[r][k])
            elif side == 'up':
                for k in range(r - 1, -1, -1):
                    add_rem(grid[k][c])
            elif side == 'down':
                for k in range(r + 1, n):
                    add_rem(grid[k][c])

        while q:
            u = q.popleft()
            for r, c in pieces[u]['cells']:
                nr, nc = r, c
                if side == 'left': nc -= 1
                elif side == 'right': nc += 1
                elif side == 'up': nr -= 1
                elif side == 'down': nr += 1
                if 0 <= nr < n and 0 <= nc < m:
                    nid = grid[nr][nc]
                    if nid != u:
                        add_rem(nid)
            for v in down[u]:
                if v == tid or v in removed:
                    continue
                if not any(s not in removed for s in downby[v]):
                    if side in ('left', 'right', 'up') or cols_intersect(v, tid):
                        add_rem(v)
        return sum(removed)

    best_c, best_s = None, ""
    for side in ("down", "up", "left", "right"):
        c = calc(side)
        if best_c is None or c < best_c:
            best_c, best_s = c, side
    print(f"{best_c} via {best_s}")

if __name__ == '__main__':
    solve()
'''

SOL_WALL_SHOOTER = r'''import sys
from collections import deque

def solve():
    toks = list(map(int, sys.stdin.read().split()))
    if not toks:
        return
    it = iter(toks)
    k = next(it)
    startX, startY = next(it), next(it)
    n = next(it)
    X1, Y1, X2, Y2 = next(it), next(it), next(it), next(it)

    def sim(x, y, dx, dy, cur):
        cx, cy, cdx, cdy, score = x, y, dx, dy, cur
        while True:
            if score >= k and cy > Y1:
                return True, 0, 0, score
            nx, ny = cx + cdx, cy + cdy
            hl = nx <= X1
            hr = nx >= X2
            ht = ny >= Y2
            hb = ny <= Y1
            if (hl or hr) and (ht or hb):
                if ht:
                    score += 2
                    cdx, cdy = -cdx, -cdy
                    cx, cy = nx, ny
                    continue
                if hb:
                    score += 1
                    return False, nx, cdx, score
            if ht:
                score += 1
                cdy = -cdy
                cx, cy = nx, ny
                continue
            if hl or hr:
                score += 1
                cdx = -cdx
                cx, cy = nx, ny
                continue
            if hb:
                return False, nx, cdx, score
            cx, cy = nx, ny

    def check(limit):
        succ, bx, dx, score = sim(startX, startY, -1, 1, 0)
        if succ:
            return True
        score = min(score, k + 2)
        visited = set()
        start_state = (score, bx, dx, startX)
        visited.add(start_state)
        q = deque([start_state])
        while q:
            sc_u, bx_u, dx_u, pc_u = q.popleft()
            stc = max(X1 + n // 2, pc_u - limit, bx_u - n // 2)
            edc = min(X2 - n // 2, pc_u + limit, bx_u + n // 2)
            if stc > edc:
                continue
            if sc_u >= k:
                return True
            for nc in range(stc, edc + 1):
                ndx = dx_u
                if bx_u == nc - n // 2:
                    ndx = -1
                elif bx_u == nc + n // 2:
                    ndx = 1
                nsucc, nbx, n_dx, nsc = sim(bx_u, Y1, ndx, 1, sc_u)
                if nsucc:
                    return True
                nsc = min(nsc, k + 2)
                st = (nsc, nbx, n_dx, nc)
                if st not in visited:
                    visited.add(st)
                    q.append(st)
        return False

    lo, hi = 0, max(X2, Y2) * 2
    ans = hi
    while lo <= hi:
        mid = (lo + hi) // 2
        if check(mid):
            ans = mid
            hi = mid - 1
        else:
            lo = mid + 1
    print(ans)

if __name__ == '__main__':
    solve()
'''

SOL_RUBIVERSE = r'''import sys
from collections import deque

def solve():
    lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    if len(lines) < 6:
        return
    grid = lines[:4]
    s = lines[4]
    query = lines[5]

    def cross(a, b):
        return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
    def vadd(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
    def vsub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
    def vneg(a): return (-a[0], -a[1], -a[2])

    face_order = []
    sr = sc = -1
    for i in range(4):
        for j in range(4):
            if grid[i][j] != '.':
                if sr == -1:
                    sr, sc = i, j
                face_order.append(grid[i][j])
    content = {face_order[i]: s[i*4:(i+1)*4] for i in range(6)}

    normal = {grid[sr][sc]: (0, 0, 1)}
    up = {grid[sr][sc]: (0, 1, 0)}
    q = deque([(sr, sc)])
    while q:
        r, c = q.popleft()
        N, U = normal[grid[r][c]], up[grid[r][c]]
        for idx, (dr, dc) in enumerate(((-1,0),(1,0),(0,-1),(0,1))):
            nr, nc = r + dr, c + dc
            if 0 <= nr < 4 and 0 <= nc < 4 and grid[nr][nc] != '.':
                fid = grid[nr][nc]
                if fid not in normal:
                    if idx == 0: nn, nu = U, vneg(N)
                    elif idx == 1: nn, nu = vneg(U), N
                    elif idx == 2: nn, nu = cross(N, U), U
                    else: nn, nu = cross(U, N), U
                    normal[fid], up[fid] = nn, nu
                    q.append((nr, nc))

    corner = (0, 0, 0)
    for ch in query:
        corner = vadd(corner, normal[ch])

    ans = []
    for fid in query:
        N, U = normal[fid], up[fid]
        R = cross(U, N)
        cands = [vsub(vadd(N, U), R), vadd(vadd(N, U), R), vsub(vsub(N, U), R), vadd(vsub(N, U), R)]
        for i, cand in enumerate(cands):
            if cand == corner:
                ans.append(content[fid][i])
                break
    print(''.join(ans))

if __name__ == '__main__':
    solve()
'''

SOL_INTERSTELLAR = r'''import sys
from collections import deque

def solve():
    tokens = sys.stdin.read().split()
    if not tokens:
        return
    it = iter(tokens)
    N = int(next(it))
    parent = {}
    children = {}
    radius = {}
    nodes = set()
    for _ in range(N):
        sec, pri, r = next(it), next(it), int(next(it))
        parent[sec] = pri
        radius[sec] = r
        children.setdefault(pri, []).append(sec)
        nodes.add(sec)
        nodes.add(pri)
    src, dst = next(it), next(it)
    if src == dst:
        print(0)
        return

    TMAX = 50
    def rel_pos(r, t):
        d = r - 1
        if d <= 0:
            return (0, 0)
        L = 8 * d
        idx = (7 * d + (t % L)) % L
        if idx < 2 * d:
            return (d - idx, -d)
        elif idx < 4 * d:
            k = idx - 2 * d
            return (-d, -d + k)
        elif idx < 6 * d:
            k = idx - 4 * d
            return (-d + k, d)
        else:
            k = idx - 6 * d
            return (d, d - k)

    roots = [u for u in nodes if u not in parent]
    pos = {}
    q = deque(roots)
    for root in roots:
        pos[root] = [(0, 0)] * (TMAX + 1)
    while q:
        u = q.popleft()
        for v in children.get(u, []):
            pos[v] = []
            rv = radius[v]
            for t in range(TMAX + 1):
                dx, dy = rel_pos(rv, t)
                pos[v].append((pos[u][t][0] + dx, pos[u][t][1] + dy))
            q.append(v)

    sx, sy = pos[src][0]
    dq = deque([(sx, sy, 0)])
    visited = {(sx, sy, 0)}
    dst_pos = pos[dst]
    while dq:
        x, y, t = dq.popleft()
        if (x, y) == dst_pos[t]:
            print(t)
            return
        if t == TMAX:
            continue
        nt = t + 1
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1),(0,0)):
            st = (x + dx, y + dy, nt)
            if st not in visited:
                visited.add(st)
                dq.append(st)

if __name__ == '__main__':
    solve()
'''

SOL_FUN_WITH_CLOCK = r'''import sys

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
'''

SOL_FOLDED_AREA = r'''import sys
import math

EPS = 1e-9

def side_of_line(p1, p2, q):
    return (p2[0]-p1[0])*(q[1]-p1[1]) - (p2[1]-p1[1])*(q[0]-p1[0])

def seg_line_intersection(a, b, p1, p2):
    ax, ay = a; bx, by = b
    p1x, p1y = p1; p2x, p2y = p2
    r = (bx - ax, by - ay)
    s = (p2x - p1x, p2y - p1y)
    denom = r[0]*s[1] - r[1]*s[0]
    if abs(denom) < EPS:
        return None
    t = ((p1x - ax)*s[1] - (p1y - ay)*s[0]) / denom
    return (ax + t*r[0], ay + t*r[1])

def clip_polygon_with_halfplane(poly, p1, p2, keep_left=True):
    res = []
    n = len(poly)
    for i in range(n):
        A = poly[i]
        B = poly[(i + 1) % n]
        sa = side_of_line(p1, p2, A)
        sb = side_of_line(p1, p2, B)
        insideA = sa >= -EPS if keep_left else sa <= EPS
        insideB = sb >= -EPS if keep_left else sb <= EPS
        if insideA and insideB:
            res.append(B)
        elif insideA and not insideB:
            ip = seg_line_intersection(A, B, p1, p2)
            if ip: res.append(ip)
        elif not insideA and insideB:
            ip = seg_line_intersection(A, B, p1, p2)
            if ip: res.append(ip)
            res.append(B)
    out = []
    for p in res:
        if not out or (abs(out[-1][0]-p[0]) > 1e-8 or abs(out[-1][1]-p[1]) > 1e-8):
            out.append(p)
    if len(out) > 1 and abs(out[0][0]-out[-1][0]) < 1e-8 and abs(out[0][1]-out[-1][1]) < 1e-8:
        out.pop()
    return out

def reflect_point(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    vx, vy = bx - ax, by - ay
    norm2 = vx*vx + vy*vy
    if norm2 < EPS:
        return p
    t = ((px - ax)*vx + (py - ay)*vy) / norm2
    projx, projy = ax + t*vx, ay + t*vy
    return (2*projx - px, 2*projy - py)

def segment_intersection(s1a, s1b, s2a, s2b):
    ax, ay = s1a; bx, by = s1b; cx, cy = s2a; dx, dy = s2b
    r = (bx - ax, by - ay)
    s = (dx - cx, dy - cy)
    denom = r[0]*s[1] - r[1]*s[0]
    def on_seg(p, q, rp):
        return (min(p[0], rp[0]) - EPS <= q[0] <= max(p[0], rp[0]) + EPS and
                min(p[1], rp[1]) - EPS <= q[1] <= max(p[1], rp[1]) + EPS)
    if abs(denom) < EPS:
        if abs((cx - ax)*r[1] - (cy - ay)*r[0]) < EPS:
            for pt in (s1a, s1b, s2a, s2b):
                if on_seg(s1a, pt, s1b) and on_seg(s2a, pt, s2b):
                    return pt
        return None
    t = ((cx - ax)*s[1] - (cy - ay)*s[0]) / denom
    u = ((cx - ax)*r[1] - (cy - ay)*r[0]) / denom
    if -EPS <= t <= 1 + EPS and -EPS <= u <= 1 + EPS:
        return (ax + t*r[0], ay + t*r[1])
    return None

def point_in_poly(pt, poly):
    x, y = pt
    inside = False
    n = len(poly)
    if n == 0:
        return False
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if min(x1, x2) - EPS <= x <= max(x1, x2) + EPS and min(y1, y2) - EPS <= y <= max(y1, y2) + EPS:
            if abs((x2 - x1)*(y - y1) - (y2 - y1)*(x - x1)) < 1e-8:
                return True
        if ((y1 > y) != (y2 > y)) and (x < (x2 - x1)*(y - y1)/(y2 - y1 + 1e-30) + x1):
            inside = not inside
    return inside

def is_on_boundary(pt, right_poly, left_ref):
    def inside_union(q):
        return point_in_poly(q, right_poly) or point_in_poly(q, left_ref)
    r = 1e-4
    flags = [inside_union((pt[0] + r*math.cos(2*math.pi*k/8), pt[1] + r*math.sin(2*math.pi*k/8))) for k in range(8)]
    if any(flags) and not all(flags):
        return True
    for poly in (right_poly, left_ref):
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            vx, vy = b[0] - a[0], b[1] - a[1]
            sl2 = vx*vx + vy*vy
            if sl2 < EPS:
                continue
            t = max(0.0, min(1.0, ((pt[0]-a[0])*vx + (pt[1]-a[1])*vy) / sl2))
            px, py = a[0] + t*vx, a[1] + t*vy
            if (px - pt[0])**2 + (py - pt[1])**2 < 1e-8:
                ang = math.atan2(vy, vx) + math.pi / 2
                if not inside_union((pt[0] + 1e-4*math.cos(ang), pt[1] + 1e-4*math.sin(ang))):
                    return True
    return False

def solve():
    data = sys.stdin.read().split()
    if not data:
        return
    area = float(data[0])
    x1, y1, x2, y2 = map(float, data[1:5])
    s = math.sqrt(area)
    square = [(0.0, 0.0), (0.0, s), (s, s), (s, 0.0)]
    p1, p2 = (x1, y1), (x2, y2)
    left_poly = clip_polygon_with_halfplane(square, p1, p2, keep_left=True)
    right_poly = clip_polygon_with_halfplane(square, p1, p2, keep_left=False)
    left_ref = [reflect_point(p, p1, p2) for p in left_poly]

    pts = list(right_poly) + list(left_ref)
    for i in range(len(right_poly)):
        e1 = (right_poly[i], right_poly[(i + 1) % len(right_poly)])
        for j in range(len(left_ref)):
            e2 = (left_ref[j], left_ref[(j + 1) % len(left_ref)])
            ip = segment_intersection(e1[0], e1[1], e2[0], e2[1])
            if ip:
                pts.append(ip)
    uniq = []
    for p in pts:
        if not any(abs(p[0]-q[0]) < 1e-6 and abs(p[1]-q[1]) < 1e-6 for q in uniq):
            uniq.append(p)
    filtered = [p for p in uniq if is_on_boundary(p, right_poly, left_ref)]
    seen = set()
    out = []
    for x, y in sorted(filtered, key=lambda p: (round(p[0], 6), round(p[1], 6))):
        rx, ry = round(x + 0.0, 2), round(y + 0.0, 2)
        if rx == -0.0: rx = 0.0
        if ry == -0.0: ry = 0.0
        key = (f"{rx:.2f}", f"{ry:.2f}")
        if key not in seen:
            seen.add(key)
            out.append(f"{key[0]} {key[1]}")
    print("\n".join(out))

if __name__ == '__main__':
    solve()
'''

SOL_CUBEMID = r'''import sys
from collections import deque

def solve():
    tokens = sys.stdin.read().split()
    if not tokens:
        return
    it = iter(tokens)
    S = int(next(it))
    g = [[list(next(it)) for _ in range(S)] for _ in range(S)]
    sl, sr, sc = int(next(it)), int(next(it)), int(next(it))
    el, er, ec = int(next(it)), int(next(it)), int(next(it))

    def iv(l, r, c):
        return 0 <= l < S and 0 <= r < S and 0 <= c < S and g[l][r][c] != 'E'

    def neighbors(l, r, c):
        res = []
        t = g[l][r][c]
        if t == 'D':
            for nl, nr, nc in ((l,r,c-1),(l,r,c+1),(l-1,r,c),(l+1,r,c)):
                if iv(nl, nr, nc): res.append((nl, nr, nc))
        elif t == 'L':
            for nl, nr, nc in ((l,r-1,c-1),(l,r+1,c+1)):
                if iv(nl, nr, nc): res.append((nl, nr, nc))
        elif t == 'R':
            for nl, nr, nc in ((l,r-1,c+1),(l,r+1,c-1)):
                if iv(nl, nr, nc): res.append((nl, nr, nc))
        elif t == 'F':
            for nl, nr, nc in ((l+1,r+1,c),(l-1,r-1,c)):
                if iv(nl, nr, nc): res.append((nl, nr, nc))
        elif t == 'B':
            for nl, nr, nc in ((l+1,r-1,c),(l-1,r+1,c)):
                if iv(nl, nr, nc): res.append((nl, nr, nc))

        for nl, nr, nc in ((l,r,c-1),(l,r,c+1),(l-1,r,c),(l+1,r,c)):
            if iv(nl, nr, nc) and g[nl][nr][nc] == 'D':
                res.append((nl, nr, nc))
        for nl, nr, nc, ch in (
            (l, r+1, c+1, 'L'), (l, r-1, c-1, 'L'),
            (l, r+1, c-1, 'R'), (l, r-1, c+1, 'R'),
            (l-1, r-1, c, 'F'), (l+1, r+1, c, 'F'),
            (l-1, r+1, c, 'B'), (l+1, r-1, c, 'B')
        ):
            if iv(nl, nr, nc) and g[nl][nr][nc] == ch:
                res.append((nl, nr, nc))
        return res

    if not iv(sl, sr, sc) or not iv(el, er, ec):
        print(-1)
        return

    vis = [[[False]*S for _ in range(S)] for _ in range(S)]
    vis[sl][sr][sc] = True
    q = deque([(sl, sr, sc, 0)])
    while q:
        l, r, c, d = q.popleft()
        if (l, r, c) == (el, er, ec):
            print(d)
            return
        for nl, nr, nc in neighbors(l, r, c):
            if not vis[nl][nr][nc]:
                vis[nl][nr][nc] = True
                q.append((nl, nr, nc, d + 1))
    print(-1)

if __name__ == '__main__':
    solve()
'''

SOL_BUBBLE_SHOOTER = r'''import sys
from collections import deque

def solve():
    lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    if not lines:
        return
    R, C = map(int, lines[0].split())
    M = int(lines[1])
    G = [['.' for _ in range(C)] for _ in range(R)]
    for i in range(M):
        row_tokens = lines[2 + i].split()
        for j in range(C):
            G[R - 1 - i][j] = row_tokens[j][0]
    colors = lines[2 + M].split()
    points = list(map(int, lines[3 + M].split()))
    P = {ch[0]: pts for ch, pts in zip(colors, points)}
    N = int(lines[4 + M])
    K = int(lines[5 + M])

    def ok(r, c):
        return 0 <= r < R and 0 <= c < C

    def clr():
        return all(G[r][c] == '.' for r in range(R) for c in range(C))

    def bfs_burst(sr, sc, col, burst_set, is_diag):
        q = deque([(sr, sc)])
        burst_set.add((sr, sc))
        while q:
            ur, uc = q.popleft()
            ds = ((0, 1), (0, -1)) if (is_diag and ur == sr and uc == sc) else ((1, 0), (-1, 0), (0, 1), (0, -1))
            for dr, dc in ds:
                nr, nc = ur + dr, uc + dc
                if ok(nr, nc) and G[nr][nc] == col and (nr, nc) not in burst_set:
                    burst_set.add((nr, nc))
                    q.append((nr, nc))

    total_bonus = 0

    def proc(hits, is_diag):
        nonlocal total_bonus
        burst_set = set()
        for hr, hc in hits:
            if G[hr][hc] != '.':
                bfs_burst(hr, hc, G[hr][hc], burst_set, is_diag)
        for br, bc in burst_set:
            G[br][bc] = '.'
        supported = set()
        q = deque()
        for j in range(C):
            if G[R - 1][j] != '.':
                supported.add((R - 1, j))
                q.append((R - 1, j))
        while q:
            cr, cc = q.popleft()
            col = G[cr][cc]
            # Lower bubble depends on upper bubble regardless of color
            if ok(cr - 1, cc) and G[cr - 1][cc] != '.' and (cr - 1, cc) not in supported:
                supported.add((cr - 1, cc))
                q.append((cr - 1, cc))
            # Horizontal neighbors depend only if same color
            for nc in (cc - 1, cc + 1):
                if ok(cr, nc) and G[cr][nc] == col and (cr, nc) not in supported:
                    supported.add((cr, nc))
                    q.append((cr, nc))
        for i in range(R):
            for j in range(C):
                if G[i][j] != '.' and (i, j) not in supported:
                    total_bonus += P.get(G[i][j], 0)
                    G[i][j] = '.'

    r, c, dr, dc = 0, N, 1, -1
    bounces = 0
    steps = 0
    while bounces < K and steps < 10000:
        if clr():
            break
        nr, nc = r + dr, c + dc
        if nr < 0 or nr >= R or nc < 0 or nc >= C:
            if nr < 0 or nr >= R: dr = -dr
            if nc < 0 or nc >= C: dc = -dc
            nr, nc = r + dr, c + dc
        hits = []
        v = ok(r + dr, c) and G[r + dr][c] != '.'
        hz = ok(r, c + dc) and G[r][c + dc] != '.'
        if v: hits.append((r + dr, c))
        if hz: hits.append((r, c + dc))
        if v or hz:
            bounces += 1
            proc(hits, False)
            steps = 0
            if v and hz:
                dr, dc = -dr, -dc
            else:
                if v: dr = -dr
                if hz: dc = -dc
            continue
        if ok(nr, nc) and G[nr][nc] != '.':
            bounces += 1
            proc([(nr, nc)], True)
            steps = 0
            dr, dc = -dr, -dc
            continue
        r, c = nr, nc
        steps += 1
    print(total_bonus)

if __name__ == '__main__':
    solve()
'''

SOL_MINIMUM_HOLES = r'''import sys
from collections import deque

def solve():
    toks = list(map(int, sys.stdin.read().split()))
    if not toks:
        return
    it = iter(toks)
    n, m = next(it), next(it)
    N = next(it)
    wallv = [[False]*(m+1) for _ in range(n+1)]
    wallh = [[False]*(m+1) for _ in range(n+1)]
    for _ in range(N):
        x1, y1, x2, y2 = next(it), next(it), next(it), next(it)
        if x1 == x2:
            for y in range(min(y1, y2), max(y1, y2)):
                if 0 < x1 <= n and 0 <= y < m:
                    wallv[x1][y] = True
        else:
            for x in range(min(x1, x2), max(x1, x2)):
                if 0 < y1 <= m and 0 <= x < n:
                    wallh[x][y1] = True

    rmap = [[-1]*m for _ in range(n)]
    regions = []
    rcnt = 0
    for y in range(m):
        for x in range(n):
            if rmap[x][y] == -1:
                min_x = max_x = x
                min_y = max_y = y
                cnt = 0
                q = deque([(x, y)])
                rmap[x][y] = rcnt
                while q:
                    cx, cy = q.popleft()
                    cnt += 1
                    min_x = min(min_x, cx); max_x = max(max_x, cx)
                    min_y = min(min_y, cy); max_y = max(max_y, cy)
                    if cx > 0 and not wallv[cx][cy] and rmap[cx-1][cy] == -1:
                        rmap[cx-1][cy] = rcnt; q.append((cx-1, cy))
                    if cx < n-1 and not wallv[cx+1][cy] and rmap[cx+1][cy] == -1:
                        rmap[cx+1][cy] = rcnt; q.append((cx+1, cy))
                    if cy > 0 and not wallh[cx][cy] and rmap[cx][cy-1] == -1:
                        rmap[cx][cy-1] = rcnt; q.append((cx, cy-1))
                    if cy < m-1 and not wallh[cx][cy+1] and rmap[cx][cy+1] == -1:
                        rmap[cx][cy+1] = rcnt; q.append((cx, cy+1))
                regions.append((min_x, max_x, min_y, max_y, cnt))
                rcnt += 1

    for min_x, max_x, min_y, max_y, cnt in regions:
        if cnt != (max_x - min_x + 1) * (max_y - min_y + 1):
            print("Invalid")
            return
    for x in range(1, n):
        for y in range(m):
            if wallv[x][y] and rmap[x-1][y] == rmap[x][y]:
                print("Invalid")
                return
    for y in range(1, m):
        for x in range(n):
            if wallh[x][y] and rmap[x][y-1] == rmap[x][y]:
                print("Invalid")
                return

    adj = [set() for _ in range(rcnt)]
    for x in range(1, n):
        for y in range(m):
            if wallv[x][y]:
                u, v = rmap[x-1][y], rmap[x][y]
                if u != v:
                    adj[u].add(v); adj[v].add(u)
    for y in range(1, m):
        for x in range(n):
            if wallh[x][y]:
                u, v = rmap[x][y-1], rmap[x][y]
                if u != v:
                    adj[u].add(v); adj[v].add(u)

    match = [-1] * rcnt
    def lca(a, b, base, p):
        used = [False] * rcnt
        while True:
            a = base[a]
            used[a] = True
            if match[a] == -1: break
            a = p[match[a]]
        while True:
            b = base[b]
            if used[b]: return b
            b = p[match[b]]

    def mark_path(v, b, children, base, p, blossom):
        while base[v] != b:
            blossom[base[v]] = blossom[base[match[v]]] = True
            p[v] = children
            children = match[v]
            v = p[match[v]]

    def find_path(root):
        used = [False] * rcnt
        p = [-1] * rcnt
        base = list(range(rcnt))
        used[root] = True
        q = deque([root])
        while q:
            v = q.popleft()
            for to in adj[v]:
                if base[v] == base[to] or match[v] == to: continue
                if to == root or (match[to] != -1 and p[match[to]] != -1):
                    curbase = lca(v, to, base, p)
                    blossom = [False] * rcnt
                    mark_path(v, curbase, to, base, p, blossom)
                    mark_path(to, curbase, v, base, p, blossom)
                    for i in range(rcnt):
                        if blossom[base[i]]:
                            base[i] = curbase
                            if not used[i]:
                                used[i] = True
                                q.append(i)
                elif p[to] == -1:
                    p[to] = v
                    if match[to] == -1: return to, p
                    to2 = match[to]
                    used[to2] = True
                    q.append(to2)
        return -1, p

    for i in range(rcnt):
        if match[i] == -1:
            v, p = find_path(i)
            while v != -1:
                pv = p[v]
                ppv = match[pv]
                match[v] = pv
                match[pv] = v
                v = ppv

    m_edges = sum(1 for x in match if x != -1) // 2
    print(rcnt - m_edges)

if __name__ == '__main__':
    solve()
'''

def run_py(code, inp):
    r = subprocess.run([sys.executable, "-c", code], input=inp, text=True, capture_output=True, timeout=5)
    assert r.returncode == 0, f"Error: {r.stderr}"
    return r.stdout.rstrip('\r\n')

def save_problem(pid, slug, title, difficulty, topics, statement, input_fmt, output_fmt, constraints, sample_cases, hidden_inputs, sol_code, editorial_body, time_limit=1000):
    folder = os.path.join(PROBLEMS_DIR, f"{pid}-{slug}")
    os.makedirs(folder, exist_ok=True)
    for sc in sample_cases:
        actual = run_py(sol_code, sc["input"])
        assert actual.strip() == sc["expectedOutput"].strip(), (
            f"Sample mismatch for {pid}-{slug}:\nExpected:\n{sc['expectedOutput']}\nActual:\n{actual}"
        )
    hidden_cases = []
    for hinp in hidden_inputs:
        hout = run_py(sol_code, hinp)
        hidden_cases.append({"input": hinp, "expectedOutput": hout})
    data = {
        "id": pid,
        "slug": f"{pid}-{slug}",
        "title": title,
        "difficulty": difficulty,
        "topics": topics,
        "timeLimitMs": time_limit,
        "memoryLimitKb": 262144,
        "statement": statement,
        "inputFormat": input_fmt,
        "outputFormat": output_fmt,
        "constraints": constraints,
        "sampleCases": sample_cases,
        "hiddenCases": hidden_cases,
    }
    with open(os.path.join(folder, "problem.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    with open(os.path.join(folder, "solution.py"), "w", encoding="utf-8") as f:
        f.write(sol_code.strip() + "\n")
    with open(os.path.join(folder, "editorial.md"), "w", encoding="utf-8") as f:
        f.write(editorial_body.strip() + f"\n\n## Reference Python Solution\n```python\n{sol_code.strip()}\n```\n")
    print(f"Generated & verified {pid}-{slug} ({len(sample_cases)} sample + {len(hidden_cases)} hidden)")

def main():
    # cv233: Ascii Homes (S13 R2)
    save_problem(
        "cv233", "ascii-homes", "Ascii Homes", "MEDIUM",
        ["CodeVita Round 2", "CodeVita Season 13 Round 2", "Strings & Parsing", "Matrices & Grids"],
        (
            "You are required to develop a program that generates and displays several ASCII art houses with different sizes and orientations, ensuring they are aligned neatly side by side along a common base level.\n\n"
            "Each house is represented using ASCII characters `/`, `\\`, `@`, `&`, and `#`:\n"
            "- Roof: formed by slashes (`/` on the left slope, `\\` on the right slope) of height `length / 2`.\n"
            "- Walls: `@` on the left wall and `&` on the right wall, spanning `height - 1` rows between the base and roof.\n"
            "- Base: `#` across the full `length`.\n\n"
            "A standard `2x4` (`H`) house and `4x6` (`H`) house look like:\n"
            "```\n"
            "2x4H:        4x6H:\n"
            "/\\            /\\\n"
            "@&           /  \\\n"
            "@&           @  &\n"
            "@&           @  &\n"
            "##           @  &\n"
            "             @  &\n"
            "             @  &\n"
            "             ####\n"
            "```\n"
            "Each specification has the form `<length>x<height><direction>`, where:\n"
            "- `length` -> even width of the house\n"
            "- `height` -> wall + base height\n"
            "- `direction` -> orientation (`H`, `U`, `D`, `L`, or `R`):\n"
            "  - `H`: upright, no tilting\n"
            "  - `U` / `D`: vertically inverted (flipped upside down with `/` and `\\` swapped)\n"
            "  - `L` / `R`: mirror reflection swapping left/right wall markers (`@` and `&`)\n\n"
            "All houses are bottom-aligned along a common baseline and placed seamlessly side by side with no extra gaps between adjacent house bounding boxes."
        ),
        "A single line containing one or more space-separated house specifications in the format `<length>x<height><direction>`.",
        "Print the resulting multi-line ASCII art houses next to each other (without trailing spaces on lines).",
        "1 <= number of houses <= 100\n2 <= length, height <= 100 (length is even)\ndirection in {U, D, L, R, H}",
        [
            {
                "input": "6x3U 4x2U 8x4L 2x2H",
                "expectedOutput": (
                    "             /\\\n"
                    "            /  \\\n"
                    "######     /    \\\n"
                    "@    &    /      \\\n"
                    "@    &####&      @\n"
                    "\\    /@  &&      @/\\\n"
                    " \\  / \\  /&      @@&\n"
                    "  \\/   \\/ ##########"
                ),
                "explanation": "6x3U and 4x2U are inverted vertically; 8x4L is upright with swapped wall symbols; 2x2H is upright. All four share the bottom baseline."
            },
            {
                "input": "4x6R 12x8H 2x6D",
                "expectedOutput": (
                    "         /\\\n"
                    "        /  \\\n"
                    "       /    \\\n"
                    "      /      \\\n"
                    "     /        \\\n"
                    "    /          \\\n"
                    " /\\ @          &\n"
                    "/  \\@          &##\n"
                    "&  @@          &@&\n"
                    "&  @@          &@&\n"
                    "&  @@          &@&\n"
                    "&  @@          &@&\n"
                    "&  @@          &@&\n"
                    "################\\/"
                ),
                "explanation": "4x6R (height 8) has swapped wall symbols; 12x8H (height 14) is upright; 2x6D (height 7) is flipped upside down."
            }
        ],
        [
            "2x2H",
            "2x4H 4x4H",
            "4x2D 4x2U",
            "6x4L 6x4R",
            "2x2H 2x2D 2x2L 2x2R 2x2U",
            "8x3H 4x5U 6x2R",
            "10x4L 2x8H 4x3D",
            "4x4H 4x4D 6x3L 8x2U 2x5R"
        ],
        SOL_ASCII_HOMES,
        "# Ascii Homes — CodeVita Season 13 Round 2\n\n## Approach\nRender each `<length>x<height><direction>` house into relative coordinates `(x, y)` from bottom `y = 0` to top `y = H + L/2 - 1`:\n- Base at `y = 0` uses `#` across `[0, L-1]`.\n- Walls at `y in [1, H-1]` place left/right wall markers (`@`/`&`, swapped for `L` and `R`).\n- Roof rows `r in [0, L/2 - 1]` place `/` at `(r, H+r)` and `\\` at `(L-1-r, H+r)`.\n- For `U` and `D`, invert `y -> (total_h - 1 - y)` and swap `/` <-> `\\`.\nPlace houses consecutively by advancing `cur_x += L`, then print from `max_y` down to `0` trimming trailing whitespace.\n\n## Complexity\n- Time & Space: `O(sum(L) * max(H + L/2))`."
    )

    # cv234: Isha And Nisha (S13 R2)
    save_problem(
        "cv234", "isha-and-nisha", "Isha And Nisha", "HARD",
        ["CodeVita Round 2", "CodeVita Season 13 Round 2", "Recursion & Backtracking", "Matrices & Grids"],
        (
            "Isha joined a custom online IQ challenge with a prize of ₹1 lakh. Unsure about solving it alone, she sought help from her twin sister Nisha.\n\n"
            "In this challenge, the participant is presented with an `N x M` letter grid containing both uppercase and lowercase alphabets. A path has been formed through the grid to create a specific word. At each time unit `T`, the individual can step into one of the four orthogonally adjacent cells — from `(r, c)` at time `T`, the next position at `T + 1` can be `(r-1, c)`, `(r+1, c)`, `(r, c-1)`, or `(r, c+1)` (1-indexed).\n\n"
            "The individual must not revisit any cell during the traversal.\n\n"
            "You are given `I` clues. Each clue specifies that at a particular time `T` (`1`-indexed character position in the word), the individual is **not** inside the subgrid `(x1, y1)` to `(x2, y2)`. However, some clues may be faulty.\n\n"
            "- If the word cannot be traced anywhere in the grid even ignoring all clues, print `Impossible`.\n"
            "- If there exists a valid path forming the word with 0 clue violations, print `All clues are correct`.\n"
            "- Otherwise, print the minimum number of faulty clues over all valid paths forming the word."
        ),
        (
            "First line: two integers `N` and `M`.\n"
            "Next `N` lines: `M` space-separated alphabet characters representing the grid.\n"
            "Next line: integer `I`, the number of clues.\n"
            "Next `2 * I` lines: for each clue, line 1 has integer `T`, and line 2 has four space-separated integers `x1 y1 x2 y2` (1-indexed).\n"
            "Last line: the target word."
        ),
        "Print `All clues are correct`, the minimum integer count of faulty clues, or `Impossible`.",
        "1 <= N, M <= 25\n1 <= T <= 25\n0 < length of word <= 30\n1-indexed coordinates.",
        [
            {
                "input": "4 4\nt C s C\nO d e V\ni T a b\ne g a N\n8\n1\n1 1 1 4\n1\n1 1 4 1\n1\n2 1 4 4\n1\n2 4 4 4\n2\n1 1 4 3\n3\n1 1 4 3\n3\n3 1 4 4\n4\n1 1 4 3\nsCVb",
                "expectedOutput": "1",
                "explanation": "Path (1,3)->(1,4)->(2,4)->(3,4) forms 'sCVb' violating only the first clue at T=1."
            },
            {
                "input": "3 3\nv a i\ns h n\na v i\n2\n1\n1 1 2 2\n3\n1 2 2 3\nnivas",
                "expectedOutput": "All clues are correct",
                "explanation": "Word 'nivas' can be formed without contradicting either clue."
            },
            {
                "input": "3 3\na d j\na c e\nn c y\n1\n1\n1 1 2 2\njecy",
                "expectedOutput": "Impossible",
                "explanation": "The word 'jecy' cannot be formed orthogonally in the grid."
            }
        ],
        [
            "2 2\na b\nd c\n0\nabcd",
            "2 2\na b\nd c\n1\n1\n1 1 1 1\nabcd",
            "2 2\na b\nd c\n2\n1\n1 1 2 2\n4\n1 1 2 2\nabcd",
            "3 3\nA a B\nb C c\nD d E\n2\n1\n1 1 1 1\n2\n2 1 3 3\nAaCcE",
            "3 3\na b a\nb c b\na b a\n2\n1\n1 1 1 1\n1\n3 3 3 3\nabc",
            "3 4\nx y z w\np q r s\nm n o t\n3\n1\n1 1 3 4\n2\n1 1 3 4\n3\n1 1 3 4\nxqno",
            "1 4\na b c d\n1\n2\n1 1 1 2\nabcd",
            "2 3\na b c\nd e f\n1\n1\n1 1 2 3\nz"
        ],
        SOL_ISHA_AND_NISHA,
        "# Isha And Nisha — CodeVita Season 13 Round 2\n\n## Approach\nRun backtracking DFS from every cell matching `word[0]` (time `T = 1`) through unvisited orthogonal neighbors matching `word[idx]`. Maintain the running count of violated clues at each step `T = idx + 1` and prune branches whose violation count reaches or exceeds the best solution found so far (`branch-and-bound`).\n\n## Complexity\n- Time: `O(N * M * 3^L)` worst-case, fast in practice due to character filtering and branch-and-bound pruning.\n- Space: `O(N * M + I)`."
    )

    # cv235: 2D Jenga (S13 R2)
    save_problem(
        "cv235", "2d-jenga", "2D Jenga", "HARD",
        ["CodeVita Round 2", "CodeVita Season 13 Round 2", "Matrices & Grids", "Graphs & Trees", "Simulation & Bit Manipulation"],
        (
            "Welcome to the Virtual 2D Floating Jenga Challenge. Blocks are arranged in a floating 2D matrix of size `N x M`, where `0` denotes empty space and each piece is represented by a unique positive integer (some pieces span multiple adjacent cells).\n\n"
            "You may extract pieces from any of the four sides: `down`, `up`, `left`, or `right`. The cost of removing a piece is equal to its integer ID. Any blocking pieces along the extraction side of the target piece (and pieces pushed in that direction) must be removed.\n\n"
            "Additionally, a piece remains stationary only if supported by at least one cell directly below it (or rests on the bottom floor row). After extraction, unsupported pieces fall due to gravity and must also be removed if they obstruct the extraction.\n\n"
            "Find the extraction side that incurs the minimum total cost to remove the designated target piece (the target piece itself is not included in the blocking removal cost)."
        ),
        (
            "First line: two integers `N` and `M`.\n"
            "Next `N` lines: `M` space-separated integers representing the Jenga grid (`0` for empty space).\n"
            "Last line: integer target piece ID."
        ),
        "Print `<Cost> via <Side>` where `<Side>` is one of `{down, up, left, right}`.",
        "1 <= N, M <= 50\n1 <= piece ID <= 500\nOnly one side produces the minimum cost.",
        [
            {
                "input": "6 5\n18 18 19 13 13\n15 12 23 13 13\n15 12 14 8 10\n5 11 11 8 9\n5 6 6 7 7\n1 1 2 3 4\n14",
                "expectedOutput": "20 via down",
                "explanation": "Extracting 14 downward removes {11, 6, 1, 2} for total cost 20, vs 40 (right), 45 (left), and 42 (up)."
            },
            {
                "input": "6 7\n9 9 1 1 1 1 1\n7 9 1 2 3 1 1\n7 9 1 4 4 1 1\n5 5 1 1 1 1 8\n11 6 6 6 6 1 8\n11 0 0 0 0 1 10\n1",
                "expectedOutput": "9 via up",
                "explanation": "Removing piece 1 from the top requires clearing enclosed pieces {4, 2, 3} for cost 9."
            }
        ],
        [
            "3 3\n1 2 3\n4 5 6\n7 8 9\n5",
            "4 4\n10 10 10 10\n10 5 5 10\n10 2 3 10\n10 10 10 10\n5",
            "4 3\n1 1 1\n2 3 4\n5 6 7\n8 9 10\n3",
            "3 4\n0 20 20 0\n1 2 3 4\n5 6 7 8\n2",
            "5 4\n1 2 3 4\n1 5 5 4\n6 5 5 7\n6 8 9 7\n10 11 12 13\n5",
            "3 3\n0 10 0\n0 5 0\n0 1 0\n5",
            "4 5\n1 1 2 3 3\n1 4 2 5 3\n6 4 7 5 8\n6 9 7 10 8\n2",
            "2 3\n5 10 15\n20 25 30\n10"
        ],
        SOL_2D_JENGA,
        "# 2D Jenga — CodeVita Season 13 Round 2\n\n## Approach\nBuild the vertical support DAG (`down` and `downby`, marking floor cells with sentinel `-1`). For each candidate extraction direction `side in {down, up, left, right}`:\n1. Enqueue all pieces blocking the target piece along rays in `side`.\n2. Propagate via BFS: any removed piece `u` pushes against pieces immediately adjacent in direction `side`, and causes any piece `v` above `u` whose supports are all removed (and falls into target's column span when extracting `down`, or unconditionally for other sides) to also be removed.\n3. Sum the unique piece IDs removed and return the minimum.\n\n## Complexity\n- Time: `O(N * M)` per direction.\n- Space: `O(N * M)`."
    )

    # cv236: Wall Shooter (S13 R2)
    save_problem(
        "cv236", "wall-shooter", "Wall Shooter", "HARD",
        ["CodeVita Round 2", "CodeVita Season 13 Round 2", "Binary Search & Sorting", "Graphs & Trees", "Simulation & Bit Manipulation"],
        (
            "In WallShooter, you control a horizontal paddle of even length `N` at the bottom of the rectangular screen bounded by `(x1, y1)` and `(x2, y2)`. A ball launches from the middle point of the paddle `(x, y)` at a 45-degree angle upward-left (`dx = -1, dy = +1`).\n\n"
            "- Each bounce off the top, left, or right wall increments your bounce count by 1 (hitting a top corner rebounds off both walls for 2 bounces).\n"
            "- When the ball returns to `y1`, your paddle must overlap `ball_x` (`[center - N/2, center + N/2]`) to reflect it upward (paddle bounces do not add to the bounce score). Hitting the left edge (`center - N/2`) forces `dx = -1`; hitting the right edge (`center + N/2`) forces `dx = +1`; otherwise `dx` is preserved.\n\n"
            "Given target bounce count `K`, find the minimized maximum single-turn distance the paddle ever needs to move between catches to achieve at least `K` bounces without dropping the ball."
        ),
        (
            "Line 1: integer `K`, target bounces.\n"
            "Line 2: two space-separated integers `x y`, initial middle point of the paddle.\n"
            "Line 3: even integer `N`, length of the paddle.\n"
            "Line 4: four space-separated integers `x1 y1 x2 y2` defining bottom-left and top-right screen corners."
        ),
        "Single integer denoting the minimized maximum paddle travel distance per catch.",
        "2 <= K <= 20\n2 <= N <= 8 (even)\n0 <= x1, y1, x2, y2 <= 25",
        [
            {"input": "2\n2 0\n2\n0 0 6 5", "expectedOutput": "0", "explanation": "The ball completes 2 bounces before needing any paddle shift."},
            {"input": "5\n2 0\n2\n0 0 6 5", "expectedOutput": "1", "explanation": "Shifting the paddle by at most 1 unit catches the ball to reach 5 bounces."},
            {"input": "3\n3 1\n2\n1 1 9 6", "expectedOutput": "5", "explanation": "Corner hit sends the ball back along its path, requiring a 5-unit paddle move."}
        ],
        [
            "2\n3 0\n2\n0 0 6 6",
            "4\n4 0\n4\n0 0 8 6",
            "6\n3 0\n2\n0 0 10 5",
            "8\n5 1\n4\n1 1 11 7",
            "10\n4 0\n2\n0 0 8 5",
            "12\n6 2\n4\n2 2 12 8",
            "15\n5 0\n6\n0 0 12 6",
            "20\n7 0\n4\n0 0 14 7"
        ],
        SOL_WALL_SHOOTER,
        "# Wall Shooter — CodeVita Season 13 Round 2\n\n## Approach\nBinary search on the maximum allowed paddle movement `limit` between catches. For a fixed `limit`, run a BFS over reachable catch states `(score, ball_x, dx, paddle_center)`, transitioning to all valid next paddle positions within `[paddle_center - limit, paddle_center + limit]` that keep the paddle inside `[x1 + N/2, x2 - N/2]` and cover `ball_x`, then deterministically simulate the ball trajectory until it reaches `K` bounces or returns to `y1`.\n\n## Complexity\n- Time: `O(log(max(X2, Y2)) * States * N * (X2 + Y2))` where `States <= (K + 3) * (X2 - X1) * 2 * (X2 - X1)`.\n- Space: `O(States)`."
    )

    # cv237: Rubiverse (S13 R2)
    save_problem(
        "cv237", "rubiverse", "Rubiverse", "HARD",
        ["CodeVita Round 2", "CodeVita Season 13 Round 2", "Matrices & Grids", "Simulation & Bit Manipulation"],
        (
            "In the mystical land of Rubiverse, every puzzle master owns a custom `2x2` Rubik's Cube inscribed with lowercase alphabets. A `4x4` net layout of the unfolded cube is given using `.` for empty cells and 6 distinct uppercase letters (`A`-`Z`) for the six faces.\n\n"
            "Scanning the `4x4` net left-to-right, top-to-bottom orders the 6 faces. A 24-character string gives the `2x2` characters (4 per face in row-major order: top-left, top-right, bottom-left, bottom-right) for those 6 faces in that order.\n\n"
            "When the net is folded cleanly into a 3D cube (bending each face 90° backward into the cube), any three faces listed in the query meet at a unique corner vertex. Print the 3 lowercase characters present at that shared corner on those three faces, in the exact order the faces appear in the query."
        ),
        (
            "First 4 lines: `4x4` net layout (`A`-`Z` for faces, `.` for empty).\n"
            "Line 5: 24-character string of lowercase face characters.\n"
            "Line 6: 3-character string of uppercase face labels specifying the target corner."
        ),
        "Print the 3 lowercase characters meeting at the specified corner, in the order of the faces in Line 6.",
        "4x4 valid cube net with 6 distinct uppercase face letters and 24 lowercase stickers.",
        [
            {"input": ".E..\nABCD\n.F..\n....\nabcdefghijklmnopqrstuvwx\nABE", "expectedOutput": "fic", "explanation": "Folding the T-cross net brings corner stickers 'f' (on A), 'i' (on B), and 'c' (on E) together."},
            {"input": "..FR\n.LD.\n..B.\n..T.\nzaqwsxedcvfrtgbnhyujmkio\nFTR", "expectedOutput": "aos", "explanation": "Folding the net aligns corner FTR with stickers 'a', 'o', and 's'."}
        ],
        [
            ".E..\nABCD\n.F..\n....\nabcdefghijklmnopqrstuvwx\nAEF",
            ".E..\nABCD\n.F..\n....\nabcdefghijklmnopqrstuvwx\nADE",
            ".E..\nABCD\n.F..\n....\nabcdefghijklmnopqrstuvwx\nBCD",
            "..FR\n.LD.\n..B.\n..T.\nzaqwsxedcvfrtgbnhyujmkio\nFLT",
            "..FR\n.LD.\n..B.\n..T.\nzaqwsxedcvfrtgbnhyujmkio\nLDB",
            "A...\nBCDE\n...F\n....\nabcdefghijklmnopqrstuvwx\nABC",
            "A...\nBCDE\n...F\n....\nabcdefghijklmnopqrstuvwx\nEDF",
            ".AB.\n..C.\n..DE\n..F.\nabcdefghijklmnopqrstuvwx\nACE"
        ],
        SOL_RUBIVERSE,
        "# Rubiverse — CodeVita Season 13 Round 2\n\n## Approach\nAnchor the first face encountered in the net with outward normal `N = (0, 0, 1)` and local up vector `U = (0, 1, 0)`. Run BFS across adjacent faces in the `4x4` net, rotating `(N, U)` by 90° around the shared edge on each step (`R = U x N`).\nThen compute the target corner's 3D vector as `C = N_1 + N_2 + N_3` for the three queried faces. On each queried face, its four row-major corners are `N + U - R`, `N + U + R`, `N - U - R`, `N - U + R`; pick the one matching `C`.\n\n## Complexity\n- Time & Space: `O(1)` (fixed 6-face cube)."
    )

    # cv238: InterStellar (S13 R2)
    save_problem(
        "cv238", "interstellar", "InterStellar", "MEDIUM",
        ["CodeVita Round 2", "CodeVita Season 13 Round 2", "Graphs & Trees", "Simulation & Bit Manipulation"],
        (
            "In a distant galaxy, planets orbit around one another in square orbits on a 2D grid. Each secondary planet orbits its primary planet in a square path of given radius `R` (counting both the primary center and secondary cell, so Chebyshev distance is `R - 1` and perimeter is `8 * (R - 1)`).\n\n"
            "At `T = 0`, every secondary planet starts horizontally to the right of its primary planet (`(+ (R-1), 0)` relative to the primary). At each unit of time, each secondary planet steps 1 cell clockwise along its square orbit (`down -> left -> up -> right`, relative to its primary).\n\n"
            "Your spaceship starts at the position of the source planet at `T = 0` and can move 1 cell per unit time in the 4 cardinal directions (or stay in place). Find the earliest time `T` (`0 <= T <= 50`) when your spaceship can occupy the same cell as the destination planet."
        ),
        (
            "First line: integer `N` (number of orbiting pairs).\n"
            "Next `N` lines: `<Secondary> <Primary> <Radius>`.\n"
            "Last line: `<Source> <Destination>`."
        ),
        "Single integer representing the earliest time required to reach the destination planet.",
        "0 <= Earliest time Required <= 50\n2 <= Total planets <= 20",
        [
            {
                "input": "2\nB A 3\nC A 5\nB C",
                "expectedOutput": "5",
                "explanation": "Wait at B until T=2 when B and C align smoothly with a 3-step transfer arriving at C at T=5."
            },
            {
                "input": "2\nB A 5\nC B 3\nA C",
                "expectedOutput": "6",
                "explanation": "C orbits B which orbits A; moving upward 5 steps from A reaches C at T=6."
            }
        ],
        [
            "1\nB A 3\nA B",
            "1\nB A 3\nA A",
            "2\nB A 2\nC A 4\nB C",
            "2\nB A 4\nC B 2\nC A",
            "3\nB A 4\nC A 6\nD B 2\nD C",
            "3\nB A 3\nC B 3\nD C 2\nA D",
            "4\nB A 5\nC A 3\nD B 2\nE C 2\nD E",
            "3\nB A 6\nC A 2\nD A 4\nC B"
        ],
        SOL_INTERSTELLAR,
        "# InterStellar — CodeVita Season 13 Round 2\n\n## Approach\nPrecompute every planet's absolute `(x, y)` coordinates for `t = 0..50` via BFS from the root central planet(s), adding each secondary planet's relative square-orbit offset to its primary planet's position at time `t`. Then run BFS over states `(x, y, t)` starting at `(pos[src][0], 0)` allowing 4 cardinal moves or waiting until `(x, y) == pos[dst][t]`.\n\n## Complexity\n- Time: `O(N * T + T^3)` with `T <= 50`.\n- Space: `O(T^3)`."
    )

    # cv239: Fun With Clock (S13 R2)
    save_problem(
        "cv239", "fun-with-clock", "Fun With Clock", "MEDIUM",
        ["CodeVita Round 2", "CodeVita Season 13 Round 2", "Greedy Algorithms", "Simulation & Bit Manipulation"],
        (
            "Deva is practicing clock angles on an ancient two-handed wall clock where the hour hand rests strictly on exact hour marks (`0, 30, 60, ..., 330` degrees) and does not sit between hours, while the minute hand can move to any integer degree.\n\n"
            "For each sequential query angle `theta` (`0 <= theta <= 360`), you must configure the two hands so that an angle of `theta` (internal or external) separates them, starting from the position left by the previous query:\n"
            "- Both hands (if moved) must rotate in **opposite directions** and **must not cross each other**.\n"
            "- Clockwise movement costs `A` per degree; counterclockwise costs `B` per degree.\n"
            "- Hour hand costs `P` per degree for the first 90° (inclusive) and `Q` beyond 90°.\n"
            "- Minute hand costs `X` per degree for the first 90° (inclusive) and `Y` beyond 90°.\n"
            "- Total cost of moving a hand by `d` degrees is `(direction_rate) * (tier_cost(d))`.\n\n"
            "Find the sum of minimum costs across all `N` sequential queries."
        ),
        (
            "Line 1: initial time `hours:minutes`.\n"
            "Line 2: integer `N` (number of queries).\n"
            "Line 3: `A B` (clockwise and counterclockwise multipliers).\n"
            "Line 4: `P Q` (hour hand tier costs).\n"
            "Line 5: `X Y` (minute hand tier costs).\n"
            "Next `N` lines: integer query angle."
        ),
        "A single integer representing the total minimum cost across all queries.",
        "0 <= Angle <= 360\n1 <= A, B, P, Q, X, Y <= 10\n1 <= N <= 20",
        [
            {"input": "2:35\n5\n10 12\n4 6\n5 1\n200\n160\n60\n130\n360", "expectedOutput": "13960", "explanation": "Sequential minimum costs are 500 + 0 + 4200 + 3380 + 5880 = 13960."},
            {"input": "8:25\n2\n6 3\n1 2\n4 7\n68\n0", "expectedOutput": "900", "explanation": "528 + 372 = 900."}
        ],
        [
            "12:00\n1\n1 2\n3 4\n5 6\n90",
            "3:15\n3\n2 5\n4 1\n3 6\n0\n180\n45",
            "6:30\n2\n7 3\n2 8\n5 1\n360\n90",
            "1:05\n4\n9 4\n2 7\n3 6\n120\n240\n60\n0",
            "11:55\n3\n1 10\n2 9\n3 8\n30\n330\n180",
            "4:20\n5\n5 2\n8 3\n4 9\n100\n200\n50\n10\n350",
            "9:45\n2\n8 3\n6 2\n7 4\n0\n180",
            "7:10\n4\n4 9\n1 5\n2 8\n15\n175\n285\n90"
        ],
        SOL_FUN_WITH_CLOCK,
        "# Fun With Clock — CodeVita Season 13 Round 2\n\n## Approach\nProcess each query sequentially. Try all 12 exact hour-hand positions `nextH = i * 30` and the two matching minute-hand positions `(nextH ± diff) mod 360`. Check both opposing direction pairs (`H CW / M CCW` and `H CCW / M CW`) ensuring `dH + dM <= safe_angular_gap` (so the hands never cross), compute tiered costs, and greedily advance `(curH, curM)` to the minimum-cost state.\n\n## Complexity\n- Time: `O(N * 48)`.\n- Space: `O(1)`."
    )

    # cv240: Folded Area (S13 R2)
    save_problem(
        "cv240", "folded-area", "Folded Area", "HARD",
        ["CodeVita Round 2", "CodeVita Season 13 Round 2", "Matrices & Grids", "Simulation & Bit Manipulation"],
        (
            "Konan is an origamist creating a character tutorial. A square sheet of paper of given `Area` lies in the first quadrant with corners `(0, 0)`, `(0, S)`, `(S, S)`, `(S, 0)` where `S = sqrt(Area)`.\n\n"
            "She draws a directed folding line from `(x1, y1)` to `(x2, y2)` (both endpoints lie on the boundary of the square), splitting the sheet into a left region and a right region relative to walking from `(x1, y1)` toward `(x2, y2)`.\n\n"
            "The left region is folded over the folding line onto the right region, forming a new folded polygon (union of the fixed right region and the reflected left region). Print all corner coordinates `(x, y)` of the outer boundary of the resulting folded polygon, sorted by `x` ascending then `y` ascending, rounded to 2 decimal places."
        ),
        (
            "Line 1: integer `Area` of the square sheet.\n"
            "Line 2: four space-separated integers `x1 y1 x2 y2` defining the directed folding line."
        ),
        "Print `M` lines, each containing `x y` rounded to two decimal places, sorted by `x` then `y`.",
        "3 < Area < 37\nEndpoints of the folding line lie on edges or corners of the square.",
        [
            {"input": "4\n0 1 1 2", "expectedOutput": "0.00 0.00\n0.00 1.00\n1.00 2.00\n2.00 0.00\n2.00 2.00", "explanation": "The folded triangle lies completely inside the remaining pentagon."},
            {"input": "9\n0 1 3 2", "expectedOutput": "0.00 0.00\n0.00 1.00\n0.75 0.00\n1.20 -0.60\n2.00 0.00\n3.00 0.00\n3.00 0.75\n3.00 2.00\n3.60 1.20", "explanation": "The reflected left trapezoid extends outside the square, creating new intersection vertices."}
        ],
        [
            "4\n0 0 2 2",
            "4\n2 0 0 2",
            "9\n1 0 2 3",
            "9\n0 2 2 3",
            "16\n0 2 4 3",
            "16\n1 4 4 1",
            "25\n0 3 5 1",
            "36\n2 0 6 4"
        ],
        SOL_FOLDED_AREA,
        "# Folded Area — CodeVita Season 13 Round 2\n\n## Approach\n1. Clip the square `[0, S] x [0, S]` against the directed line `p1 -> p2` using Sutherland-Hodgman half-plane clipping to obtain `left_poly` and `right_poly`.\n2. Reflect every vertex of `left_poly` across line `p1 -> p2` to form `left_ref`.\n3. Collect all vertices of `right_poly`, `left_ref`, and pairwise edge intersections between `right_poly` and `left_ref`.\n4. Filter to points that lie on the outer boundary of `union(right_poly, left_ref)` (not strictly interior to the union), deduplicate, format to 2 decimals, and sort by `(x, y)`.\n\n## Complexity\n- Time & Space: `O(1)` (polygons have at most 6 vertices)."
    )

    # cv241: Cubemid (S13 R2)
    save_problem(
        "cv241", "cubemid", "Cubemid", "MEDIUM",
        ["CodeVita Round 2", "CodeVita Season 13 Round 2", "Graphs & Trees", "Matrices & Grids"],
        (
            "Deep beneath ancient sands lies Cubemid, an `S x S x S` 3D grid of interconnected chambers indexed `(Layer, Row, Column)` (0-indexed from front layer `0` to back layer `S-1`, top row `0` to bottom row `S-1`).\n\n"
            "Each chamber is marked with one of:\n"
            "- `E`: Empty space (impassable)\n"
            "- `D`: Flat floor connecting to adjacent `D` chambers (left, right, front, back in the same row `Row`) and accessible slopes\n"
            "- `R`: Diagonal slope connecting `(l, r, c)` to `(l, r-1, c+1)` and `(l, r+1, c-1)`\n"
            "- `L`: Diagonal slope connecting `(l, r, c)` to `(l, r-1, c-1)` and `(l, r+1, c+1)`\n"
            "- `F`: Layer slope connecting `(l, r, c)` to `(l+1, r+1, c)` and `(l-1, r-1, c)`\n"
            "- `B`: Layer slope connecting `(l, r, c)` to `(l+1, r-1, c)` and `(l-1, r+1, c)`\n\n"
            "Determine the minimum number of steps required to travel from the starting chamber to the gold chamber."
        ),
        (
            "Line 1: integer `S`.\n"
            "Next `S * S` lines: each line has `S` characters (`E, D, R, L, F, B`), given layer by layer from Layer `0` to Layer `S-1`.\n"
            "Second-last line: three integers `sl sr sc` (start chamber).\n"
            "Last line: three integers `el er ec` (gold chamber)."
        ),
        "Single integer indicating the minimum number of steps to reach the gold chamber (or `-1` if unreachable).",
        "3 <= S <= 10",
        [
            {"input": "3\nDEE\nELD\nEEE\nEEE\nEED\nEEE\nEEE\nEED\nDRE\n0 0 0\n2 2 0", "expectedOutput": "6", "explanation": "Path traverses (0,0,0)->(0,1,1)->(0,1,2)->(1,1,2)->(2,1,2)->(2,2,1)->(2,2,0) in 6 steps."},
            {"input": "4\nDEEE\nELEE\nEELD\nEEEE\nDEEE\nEEEE\nEEED\nEEEE\nDEEE\nEEEE\nEEED\nEEEE\nDEEE\nELEE\nEELD\nEEEE\n0 0 0\n2 2 3", "expectedOutput": "5", "explanation": "Traverses L slopes down to row 2 and across layers to (2,2,3) in 5 steps."},
            {"input": "3\nDEE\nEEE\nEED\nEEE\nFEE\nEEB\nEEE\nDDD\nEEE\n0 0 0\n0 2 2", "expectedOutput": "6", "explanation": "Uses F and B ramps across layers to reach (0,2,2) in 6 steps."}
        ],
        [
            "3\nDDD\nEEE\nEEE\nEEE\nEEE\nEEE\nEEE\nEEE\nEEE\n0 0 0\n0 0 2",
            "3\nDED\nEEE\nEEE\nEEE\nEEE\nEEE\nEEE\nEEE\nEEE\n0 0 0\n0 0 2",
            "3\nDEE\nELE\nEED\nEEE\nEEE\nEEE\nEEE\nEEE\nEEE\n0 0 0\n0 2 2",
            "3\nDDD\nEEE\nEEE\nDDD\nEEE\nEEE\nDDD\nEEE\nEEE\n0 0 0\n2 0 2",
            "3\nDDD\nELE\nEED\nDDD\nFEE\nEED\nDDD\nDDD\nEEE\n0 0 0\n2 1 2",
            "4\nDDDD\nEEEE\nEEEE\nEEEE\nDEEE\nEEEE\nEEEE\nEEEE\nDEEE\nEEEE\nEEEE\nEEEE\nDDDD\nEEEE\nEEEE\nEEEE\n0 0 3\n3 0 3",
            "3\nDEE\nELE\nEEE\nEEE\nEEE\nEER\nEEE\nEEE\nDDD\n0 0 0\n0 0 0",
            "3\nDEE\nRRE\nEED\nEEE\nFEE\nEEB\nEEE\nDDD\nEED\n0 0 0\n2 2 2"
        ],
        SOL_CUBEMID,
        "# Cubemid — CodeVita Season 13 Round 2\n\n## Approach\nModel the `S x S x S` 3D cube as an unweighted graph where valid transitions depend on both the current chamber type (`D`, `L`, `R`, `F`, `B`) and matching destination ramps/floors. Run standard BFS from `(sl, sr, sc)` to `(el, er, ec)`.\n\n## Complexity\n- Time & Space: `O(S^3)`."
    )

    # cv242: Bubble Shooter (S13 R2)
    save_problem(
        "cv242", "bubble-shooter", "Bubble Shooter", "HARD",
        ["CodeVita Round 2", "CodeVita Season 13 Round 2", "Matrices & Grids", "Simulation & Bit Manipulation"],
        (
            "On an `R x C` screen (`(0, 0)` at bottom-left, top `M` rows populated with bubbles of colors `'A'`-`'Z'` or `'.'`), a shooter at column `N` (bottom row) launches diagonally upward-left at 45°.\n\n"
            "Rules:\n"
            "- Wall rebounds do not count toward the `K`-bounce quota; only bubble collisions count as bounces.\n"
            "- Cardinal hits (up/down/left/right) burst the hit bubble and all 4-connected same-color bubbles; pure diagonal hits burst the target bubble and its horizontally connected same-color row neighbors, reflecting the shooter backward.\n"
            "- After each burst, any remaining bubbles lose support unless connected to the top ceiling row via either: (a) vertical attachment directly below an already-supported bubble of any color, or (b) horizontal attachment to a supported bubble of the **same** color.\n"
            "- All unsupported bubbles fall as **bonus bubbles**, awarding their color's points.\n\n"
            "Compute the total bonus points scored after `K` bubble bounces (or once all bubbles are cleared)."
        ),
        (
            "Line 1: `R C`\n"
            "Line 2: `M`\n"
            "Next `M` lines: `C` space-separated tokens (`A`-`Z` or `.`).\n"
            "Next line: space-separated color characters.\n"
            "Next line: space-separated point values for each color.\n"
            "Second-to-last line: integer `N` (launch column, 0-indexed).\n"
            "Last line: integer `K` (bounces allowed)."
        ),
        "Single integer defining total bonus points scored.",
        "10 <= R, C <= 24\nM < R\n0 < N < C\n1 <= K <= 11",
        [
            {"input": "10 12\n6\nO P O G G G G G B B R R\nO P O R R O O R Y B B P\nO B P B B B B B Y B B Y\nO B P B B G G R Y Y O .\n. R P B G G R Y Y Y O .\n. . B G G G G G G Y . .\nO P G B R Y\n5 6 8 10 7 4\n3\n2", "expectedOutput": "7", "explanation": "After 2 bounces, 1 unsupported Red bubble falls for 7 bonus points."},
            {"input": "10 12\n6\nO P O G G G G G B B R R\nO P O R R O O R Y B B P\nO B P B B B B B Y B B Y\nO B P B G G G R Y Y O .\n. . P B G R R Y Y Y O .\n. . B G G G G G G Y . .\nO P G B R Y\n9 8 10 15 8 4\n3\n3", "expectedOutput": "16", "explanation": "2 Red bubbles (8 pts each) lose support on bounce 3, scoring 16."},
            {"input": "10 12\n6\nO P O G G G G G B B R R\nO P O R R O O R Y B B P\nO B P P P P P P Y B B Y\nO B P B B G G P Y Y O .\n. . P B G G R Y Y Y O .\n. . . G G G G G G Y . .\nO P G B R Y\n5 6 8 10 7 4\n3\n1", "expectedOutput": "0", "explanation": "Diagonal hit on bounce 1 bursts no dependent bonus bubbles."}
        ],
        [
            "10 10\n4\nR R R R R R R R R R\nG G B B Y Y P P O O\nG G B B Y Y P P O O\n. . . . . . . . . .\nR G B Y P O\n5 10 15 20 25 30\n5\n1",
            "10 10\n4\nR R R R R R R R R R\nG G B B Y Y P P O O\nG G B B Y Y P P O O\n. . . . . . . . . .\nR G B Y P O\n5 10 15 20 25 30\n5\n3",
            "10 12\n5\nA A A B B B C C C D D D\nA B B B C C C D D D E E\n. . B . . C . . D . . E\n. . B . . . . . . . . .\n. . . . . . . . . . . .\nA B C D E\n10 20 30 40 50\n4\n2",
            "10 12\n5\nA A A B B B C C C D D D\nA B B B C C C D D D E E\n. . B . . C . . D . . E\n. . B . . . . . . . . .\n. . . . . . . . . . . .\nA B C D E\n10 20 30 40 50\n6\n4",
            "12 12\n4\nX X X Y Y Y Z Z Z W W W\nX Y Z W X Y Z W X Y Z W\n. Y Z . . Y Z . . Y Z .\n. . . . . . . . . . . .\nX Y Z W\n3 6 9 12\n2\n5",
            "12 12\n4\nX X X Y Y Y Z Z Z W W W\nX Y Z W X Y Z W X Y Z W\n. Y Z . . Y Z . . Y Z .\n. . . . . . . . . . . .\nX Y Z W\n3 6 9 12\n8\n5",
            "10 12\n6\nO P O G G G G G B B R R\nO P O R R O O R Y B B P\nO B P B B B B B Y B B Y\nO B P B B G G R Y Y O .\n. R P B G G R Y Y Y O .\n. . B G G G G G G Y . .\nO P G B R Y\n5 6 8 10 7 4\n7\n4",
            "10 12\n6\nO P O G G G G G B B R R\nO P O R R O O R Y B B P\nO B P B B B B B Y B B Y\nO B P B B G G R Y Y O .\n. R P B G G R Y Y Y O .\n. . B G G G G G G Y . .\nO P G B R Y\n5 6 8 10 7 4\n5\n6"
        ],
        SOL_BUBBLE_SHOOTER,
        "# Bubble Shooter — CodeVita Season 13 Round 2\n\n## Approach\nSimulate the shooter step-by-step on the grid (wall reflections do not increment bounce counter; bubble hits do). On each collision:\n1. BFS to remove directly popped bubbles (4-connected same color for cardinal hit; horizontal same color for diagonal hit).\n2. Multi-source BFS from the top row `R - 1` downward (`cr - 1`) for any color, and sideways (`cc ± 1`) for matching colors, to mark all still-supported bubbles.\n3. Any unmarked bubble drops and adds its color's score to the bonus total.\n\n## Complexity\n- Time: `O(K * R * C + steps)`.\n- Space: `O(R * C)`."
    )

    # cv243: Minimum Holes (S13 R2)
    save_problem(
        "cv243", "minimum-holes", "Minimum Holes", "HARD",
        ["CodeVita Round 2", "CodeVita Season 13 Round 2", "Graphs & Trees", "Matrices & Grids"],
        (
            "A rectangular cardboard container of dimensions `n x m` contains `N` internal partition lines parallel to the X-axis or Y-axis (each specified by `x1 y1 x2 y2`). Partition lines may overlap.\n\n"
            "You need to drill holes through internal partition walls so that **every enclosed partition (room) contains at least one hole** (a single hole drilled in a shared wall gives access to both adjacent rooms).\n\n"
            "An input is `Invalid` if any resulting partition is not a rectangle/square or if a partition line cuts partially into a region without dividing it cleanly.\n\n"
            "Output the minimum number of holes required, or `Invalid`."
        ),
        (
            "Line 1: two integers `n` and `m` (container width and height).\n"
            "Line 2: integer `N` (number of internal partition lines).\n"
            "Next `N` lines: `x1 y1 x2 y2` endpoints of each axis-aligned partition line."
        ),
        "Single integer denoting the minimum number of holes required, or `Invalid`.",
        "1 < N <= 50\n1 <= n, m <= 100\n0 <= x, y <= 100\nPartition lines are axis-aligned and may overlap.",
        [
            {"input": "5 4\n5\n1 0 1 3\n1 2 5 2\n1 1 1 4\n3 1 3 4\n0 1 5 1", "expectedOutput": "4", "explanation": "The box divides into 7 rectangular rooms; maximum matching of 3 pairs gives 7 - 3 = 4 holes."},
            {"input": "4 8\n9\n1 4 1 8\n0 6 4 6\n1 0 1 4\n1 3 4 3\n2 3 2 6\n3 6 3 8\n3 0 3 3\n1 0 1 2\n3 3 3 5", "expectedOutput": "Invalid", "explanation": "Incomplete partition lines leave non-rectangular regions, so the layout is Invalid."}
        ],
        [
            "4 4\n2\n2 0 2 4\n0 2 4 2",
            "4 4\n2\n1 0 1 4\n2 0 2 4",
            "4 4\n1\n2 0 2 3",
            "6 6\n5\n2 0 2 6\n4 0 4 6\n0 2 2 2\n2 3 4 3\n4 4 6 4",
            "5 5\n4\n1 0 1 4\n0 1 4 1\n4 1 4 5\n1 4 5 4",
            "6 4\n4\n2 0 2 4\n4 0 4 4\n0 2 6 2\n1 0 1 2",
            "3 3\n2\n1 0 1 3\n2 0 2 3",
            "4 4\n4\n1 0 1 4\n2 0 2 4\n3 0 3 4\n0 2 4 2"
        ],
        SOL_MINIMUM_HOLES,
        "# Minimum Holes — CodeVita Season 13 Round 2\n\n## Approach\n1. Mark all unit grid edges blocked by vertical (`wallv`) and horizontal (`wallh`) partition segments.\n2. Flood-fill cells to extract connected regions `0..R-1`. Each region must equal `(max_x - min_x + 1) * (max_y - min_y + 1)` in area, and no internal wall segment may have the same region on both sides; otherwise print `Invalid`.\n3. Build the region adjacency graph where an edge connects two distinct regions sharing a wall. One hole covers up to 2 adjacent regions (an edge), so covering all `R` regions with minimum holes equals an **Edge Cover**: `R - max_matching(G)`.\n4. Because general planar region graphs can contain odd cycles (e.g. pinwheels), compute exact maximum unweighted matching using **Edmonds' Blossom Algorithm**.\n\n## Complexity\n- Time: `O(n * m + R^3)`.\n- Space: `O(n * m + R^2)`."
    )

if __name__ == "__main__":
    main()
