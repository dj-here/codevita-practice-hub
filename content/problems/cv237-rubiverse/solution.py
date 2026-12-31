import sys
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
