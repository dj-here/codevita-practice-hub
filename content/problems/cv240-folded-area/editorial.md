# Folded Area — CodeVita Season 13 Round 2

## Approach
1. Clip the square `[0, S] x [0, S]` against the directed line `p1 -> p2` using Sutherland-Hodgman half-plane clipping to obtain `left_poly` and `right_poly`.
2. Reflect every vertex of `left_poly` across line `p1 -> p2` to form `left_ref`.
3. Collect all vertices of `right_poly`, `left_ref`, and pairwise edge intersections between `right_poly` and `left_ref`.
4. Filter to points that lie on the outer boundary of `union(right_poly, left_ref)` (not strictly interior to the union), deduplicate, format to 2 decimals, and sort by `(x, y)`.

## Complexity
- Time & Space: `O(1)` (polygons have at most 6 vertices).

## Reference Python Solution
```python
import sys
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
```
