import json
import os
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBLEMS_DIR = os.path.join(REPO_ROOT, "content", "problems")

# ==============================================================================
# VERIFIED SEASON 12 & SEASON 11 ROUND 2 SOLUTIONS (PYTHON 3)
# ==============================================================================

SOL_CARGO_SHIPPING = r'''import sys
from collections import defaultdict

def solve():
    lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    if not lines:
        return
    N = int(lines[0])
    parent = {}
    for i in range(1, N + 1):
        parts = lines[i].split()
        junc = parts[0]
        for ch in parts[1:]:
            parent[ch] = junc
    seq = lines[N + 1].split()
    costs = list(map(int, lines[N + 2].split()))
    K = int(lines[N + 3])

    open_from = {}
    switches = defaultdict(int)
    total = 0

    for gate, cost in zip(seq, costs):
        path = []
        cur = gate
        while cur != "warehouse" and cur in parent:
            p = parent[cur]
            path.append((p, cur))
            cur = p
        if cur != "warehouse":
            total += cost
            continue
        blocked = any(open_from.get(p) != ch and switches[p] >= K for p, ch in path)
        if blocked:
            total += cost
        else:
            for p, ch in path:
                if open_from.get(p) != ch:
                    open_from[p] = ch
                    switches[p] += 1
    print(total)

if __name__ == '__main__':
    solve()
'''

SOL_AGILANS_PROJECT = r'''import sys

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
'''

SOL_BANDS_3 = r'''import sys
import math

def solve():
    lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    if len(lines) < 5:
        return
    S = int(lines[0])
    s1 = tuple(map(int, lines[1].split()))
    seq1 = lines[2]
    s2 = tuple(map(int, lines[3].split()))
    seq2 = lines[4]

    delta = {
        'u': (0, -1, 0),
        'd': (0, 1, 0),
        'b': (1, 0, 0),
        'f': (-1, 0, 0),
        'r': (0, 0, 1),
        'l': (0, 0, -1),
    }

    def trace(start, seq):
        pts = [start]
        cur = start
        for ch in seq[:-1]:
            d = delta[ch]
            nxt = (cur[0] + d[0], cur[1] + d[1], cur[2] + d[2])
            if not (0 <= nxt[0] < S and 0 <= nxt[1] < S and 0 <= nxt[2] < S):
                return None
            pts.append(nxt)
            cur = nxt
        # Check last move returns to start
        d = delta[seq[-1]]
        if (cur[0] + d[0], cur[1] + d[1], cur[2] + d[2]) != start:
            return None
        return pts

    p1 = trace(s1, seq1)
    p2 = trace(s2, seq2)
    if p1 is None or p2 is None or (set(p1) & set(p2)):
        print("Impossible")
        return

    # Exact 3D Gauss linking number via solid angle of segment pairs
    def dot(a, b): return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]
    def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
    def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
    def norm(a): return math.sqrt(dot(a, a))

    def solid_angle(a, b, c):
        na, nb, nc = norm(a), norm(b), norm(c)
        num = dot(a, cross(b, c))
        den = na*nb*nc + dot(a, b)*nc + dot(b, c)*na + dot(c, a)*nb
        return 2.0 * math.atan2(num, den)

    lk = 0.0
    n1, n2 = len(p1), len(p2)
    for i in range(n1):
        a0, a1 = p1[i], p1[(i + 1) % n1]
        for j in range(n2):
            b0, b1 = p2[j], p2[(j + 1) % n2]
            r00 = sub(b0, a0)
            r01 = sub(b1, a0)
            r10 = sub(b0, a1)
            r11 = sub(b1, a1)
            lk += solid_angle(r00, r01, r11) + solid_angle(r00, r11, r10)
    lk /= (4.0 * math.pi)
    if abs(round(lk)) > 0:
        print("Impossible")
        return

    # Count cells where band 1 is above band 2 (y1 < y2 at same (ly, x)) vs vice versa
    c12 = sum(1 for a in p1 for b in p2 if a[0] == b[0] and a[2] == b[2] and a[1] < b[1])
    c21 = sum(1 for a in p1 for b in p2 if a[0] == b[0] and a[2] == b[2] and b[1] < a[1])
    print(max(c12, c21))

if __name__ == '__main__':
    solve()
'''

SOL_MAXIMUM_STRENGTH = r'''import sys
import heapq

def solve():
    tokens = sys.stdin.read().split()
    if not tokens:
        return
    it = iter(tokens)
    N, M = int(next(it)), int(next(it))
    shark = []
    sr = sc = dr = dc = 0
    for i in range(N):
        row = []
        for j in range(M):
            v = next(it)
            if v == 'S':
                sr, sc = i, j
                row.append(0)
            elif v == 'D':
                dr, dc = i, j
                row.append(0)
            else:
                row.append(int(v))
        shark.append(row)
    tm = [[int(next(it)) for _ in range(M)] for _ in range(N)]
    K = int(next(it))

    pq = [(0, -K, sr, sc)]
    max_s = [[-1] * M for _ in range(N)]
    while pq:
        t, neg_s, r, c = heapq.heappop(pq)
        s = -neg_s
        if r == dr and c == dc:
            print(f"{t} {s}")
            return
        if s <= max_s[r][c]:
            continue
        max_s[r][c] = s
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < N and 0 <= nc < M:
                ns = s - 1 - shark[nr][nc]
                if ns >= 0 and ns > max_s[nr][nc]:
                    heapq.heappush(pq, (t + tm[nr][nc], -ns, nr, nc))
    print("Not Possible")

if __name__ == '__main__':
    solve()
'''

SOL_MIN_OFFICE_HOURS = r'''import sys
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
'''

SOL_CHESS_KEY = r'''import sys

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
'''

SOL_CHRISTMAS_TOWER = r'''import sys

def solve():
    tokens = list(map(int, sys.stdin.read().split()))
    if not tokens:
        return
    L = tokens[0]
    blocks = sorted(tokens[1:6])

    dp = [-1] * (L + 1)
    dp[0] = 0
    for b in blocks:
        for h in range(b, L + 1):
            if dp[h - b] != -1 and dp[h - b] + 1 > dp[h]:
                dp[h] = dp[h - b] + 1

    if dp[L] == -1:
        print("Impossible")
        return

    freq = {}
    rem = L
    while rem > 0:
        for b in blocks:
            if rem - b >= 0 and dp[rem] == dp[rem - b] + 1:
                freq[b] = freq.get(b, 0) + 1
                rem -= b
                break

    ordered = sorted(freq.keys(), key=lambda x: (-freq[x], x))
    print(" ".join(map(str, ordered)))

if __name__ == '__main__':
    solve()
'''

SOL_CLASH_OF_CLANS = r'''import sys
from collections import defaultdict

def solve():
    lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    if len(lines) < 4:
        return
    D = list(map(int, lines[0].split()))
    S = list(map(int, lines[1].split()))
    C = list(map(int, lines[2].split()))
    B = int(lines[3])

    groups = defaultdict(list)
    for d, s, c in zip(D, S, C):
        groups[c].append((s, d))

    dp = [0] * (B + 1)
    for items in groups.values():
        ndp = dp[:]
        for s, d in items:
            for cap in range(s, B + 1):
                if dp[cap - s] + d > ndp[cap]:
                    ndp[cap] = dp[cap - s] + d
        dp = ndp
    print(max(dp))

if __name__ == '__main__':
    solve()
'''

SOL_GETAWAY_GALA = r'''import sys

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
'''

SOL_SUBSTRING_QUEST = r'''import sys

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
    # Season 12 Round 2
    save_problem(
        "cv244", "cargo-shipping", "Cargo Shipping", "MEDIUM",
        ["CodeVita Round 2", "CodeVita Season 12 Round 2", "Graphs & Trees", "Simulation & Bit Manipulation"],
        (
            "At a busy airport, a conveyor belt tree routes goods from flight gates to a central `warehouse`. Each junction connects to incoming paths from child junctions or gates, but can only keep **one** incoming path open at a time (opening a new path closes the previous one).\n\n"
            "Initially all paths are closed. Each junction can be switched at most `K` times total. If routing an incoming item from its gate to `warehouse` requires switching any junction that has already reached `K` switches, that item cannot pass and must be manually carried to the warehouse at cost `cost[i]` (without switching any junctions along its path).\n\n"
            "Process the goods sequentially from left to right and compute the total manual shifting cost."
        ),
        (
            "Line 1: integer `N`, number of conveyor description lines (given in arbitrary order).\n"
            "Next `N` lines: `<junction_id> <child_1> <child_2> ...` describing directed edges flowing from child gates/junctions to `<junction_id>`.\n"
            "Next line: space-separated gate names for incoming items.\n"
            "Next line: space-separated manual shifting costs for each item.\n"
            "Last line: integer `K`, switching limit per junction."
        ),
        "Single integer representing the total manual shifting cost.",
        "1 <= goods <= 50\n1 <= junctions <= 50\n1 <= K <= 10\n1 <= cost[i] <= 100",
        [
            {
                "input": "6\nwarehouse jun1 jun3\njun1 jun2\njun2 jun4 jun6\njun4 flyhigh\njun6 jetstream falconflies\njun3 bharataero\nflyhigh falconflies bharataero jetstream flyhigh bharataero\n4 2 9 15 7 3\n2",
                "expectedOutput": "22",
                "explanation": "Warehouse locks after 2 switches; jetstream (15) and flyhigh (7) are carried manually for cost 22."
            },
            {
                "input": "4\nwarehouse jun1\njun1 thunderbird jun2 jun3\njun2 aeronova\njun3 jetstream starwing\njetstream starwing aeronova jetstream jetstream thunderbird aeronova jetstream thunderbird aeronova\n9 6 3 12 15 7 2 6 3 4\n3",
                "expectedOutput": "16",
                "explanation": "jun1 locks after 3 switches, leaving thunderbird/aeronova items for manual cost 7+2+3+4 = 16."
            }
        ],
        [
            "2\nwarehouse j1\nj1 g1 g2\ng1 g2 g1 g2\n10 20 30 40\n1",
            "2\nwarehouse j1\nj1 g1 g2\ng1 g2 g1 g2\n10 20 30 40\n2",
            "3\nwarehouse a b\na g1 g2\nb g3\ng1 g2 g1 g3 g1 g3\n5 8 10 12 7 3\n2",
            "1\nwarehouse g1 g2 g3\ng1 g2 g3 g1 g2\n10 20 30 40 50\n2",
            "4\nwarehouse j1 j2\nj1 j3\nj3 g1 g2\nj2 g3 g4\ng1 g3 g2 g4 g1 g2\n4 6 8 10 12 14\n1",
            "3\nwarehouse x\nx y\ny g1 g2\ng1 g1 g2 g1 g2\n100 50 25 10 5\n2",
            "2\nj1 g1 g2\nwarehouse j1 g3\ng1 g3 g2 g1 g3\n11 22 33 44 55\n2",
            "1\nwarehouse g1\ng1 g1 g1\n5 10 15\n1"
        ],
        SOL_CARGO_SHIPPING,
        "# Cargo Shipping — CodeVita Season 12 Round 2\n\n## Approach\nInvert the edge list into a `child -> parent` map pointing toward `warehouse`. For each item:\n1. Walk the unique path of `(parent, child)` hops up to `warehouse`.\n2. Check if any junction along the path needs to change its active child and has already hit `K` switches.\n3. If blocked, add `cost[i]` without changing junction states; otherwise apply the needed switches.\n\n## Complexity\n- Time: `O(G * N)`.\n- Space: `O(N)`."
    )

    save_problem(
        "cv245", "agilans-project", "Agilan's Project", "MEDIUM",
        ["CodeVita Round 2", "CodeVita Season 12 Round 2", "Simulation & Bit Manipulation"],
        (
            "Agilan starts at `(ax, ay)` facing **North** and follows `N` driving instructions (`left`, `right`, `straight`, `back`, each paired with a distance `d`). Due to traffic, Agilan made **at most one** wrong turn (executed a different turn type while still driving the exact distance `d` of that step), missing Rabin's residence `(rx, ry)`.\n\n"
            "Standard 90-degree compass turns apply (`left`: N->W->S->E->N; `right`: N->E->S->W->N; `straight`: keep heading; `back`: U-turn).\n\n"
            "Identify if correcting exactly one turn allows Agilan to arrive at `(rx, ry)`."
        ),
        (
            "Line 1: integer `N`.\n"
            "Next `N` lines: `<turn> <distance>`.\n"
            "Second-last line: `ax ay` (Agilan's start).\n"
            "Last line: `rx ry` (Rabin's destination)."
        ),
        "Print `No` if impossible by changing one turn; otherwise print `Yes`, then `<wrong_turn> <dist>`, then `<correct_turn> <dist>`.",
        "3 <= N <= 104\n1 <= distance <= 50",
        [
            {"input": "5\nright 5\nleft 3\nleft 3\nright 1\nright 2\n0 0\n0 2", "expectedOutput": "Yes\nright 1\nleft 1", "explanation": "Changing the 4th instruction from 'right 1' to 'left 1' reaches (0, 2)."},
            {"input": "8\nstraight 5\nright 2\nright 7\nright 5\nstraight 1\nleft 2\nleft 3\nright 4\n0 0\n12 14", "expectedOutput": "No", "explanation": "No single turn replacement lands on (12, 14)."}
        ],
        [
            "3\nstraight 5\nright 3\nleft 2\n0 0\n-3 7",
            "3\nright 4\nleft 2\nleft 4\n1 1\n1 7",
            "4\nleft 2\nright 3\nback 2\nstraight 1\n0 0\n5 5",
            "4\nstraight 2\nright 3\nright 2\nright 3\n0 0\n0 0",
            "4\nstraight 2\nright 3\nleft 2\nright 3\n0 0\n6 0",
            "5\nright 2\nleft 4\nright 2\nleft 4\nstraight 1\n2 3\n6 12",
            "3\nback 5\nleft 2\nright 3\n0 0\n0 8",
            "4\nleft 3\nleft 3\nleft 3\nleft 3\n10 10\n4 10"
        ],
        SOL_AGILANS_PROJECT,
        "# Agilan's Project — CodeVita Season 12 Round 2\n\n## Approach\nWith `N <= 104`, brute-forcing every `(instruction_index, replacement_turn)` pair takes at most `3 * N` simulations of length `N` (`~32,000` operations total), finding the exact mismatched instruction and replacement turn cleanly.\n\n## Complexity\n- Time: `O(N^2)`.\n- Space: `O(N)`."
    )

    save_problem(
        "cv246", "bands-3", "Bands 3", "HARD",
        ["CodeVita Round 2", "CodeVita Season 12 Round 2", "Simulation & Bit Manipulation", "Graphs & Trees"],
        (
            "Two closed friendship bands lie inside a 3D `S x S x S` cube indexed `(ly, y, x)` (`0 <= ly, y, x < S`). Each band is specified by a starting cell and a closed sequence of unit moves:\n"
            "- `u`: `y - 1` (up)\n"
            "- `d`: `y + 1` (down)\n"
            "- `b`: `ly + 1` (deeper into cube)\n"
            "- `f`: `ly - 1` (closer to front)\n"
            "- `r`: `x + 1` (right)\n"
            "- `l`: `x - 1` (left)\n\n"
            "No cell may be occupied by both bands, and the bands cannot be separated without cutting if they are topologically interlocked in 3D space.\n\n"
            "If the bands overlap, leave the cube, or are interlocked, print `Impossible`. Otherwise, print `max(count(band1 above band2), count(band2 above band1))` where cell `(ly1, y1, x1)` is above `(ly2, y2, x2)` iff `ly1 == ly2`, `x1 == x2`, and `y1 < y2`."
        ),
        (
            "Line 1: integer `S`.\n"
            "Line 2: `ly y x` starting position of Band 1.\n"
            "Line 3: movement sequence of Band 1.\n"
            "Line 4: `ly y x` starting position of Band 2.\n"
            "Line 5: movement sequence of Band 2."
        ),
        "Single integer maximum above-count if separable, else `Impossible`.",
        "4 <= S < 40",
        [
            {"input": "4\n1 0 1\ndddrrbuuullf\n0 1 0\nrrbbbllfff", "expectedOutput": "Impossible", "explanation": "Band 1 and Band 2 are topologically interlocked like two chain links."},
            {"input": "4\n0 0 0\nrrrbbblllfff\n0 1 0\nrrrbbblllfff", "expectedOutput": "12", "explanation": "Band 1 sits directly above Band 2 with 12 aligned cells and linking number 0."}
        ],
        [
            "5\n1 1 1\nddrrruuull\n0 2 2\nbbbrfffl",
            "5\n0 0 0\nrrrrbbbbllllffff\n0 2 0\nrrrrbbbbllllffff",
            "5\n0 0 0\nrrrrddddlllluuuu\n0 1 1\nrrddlluu",
            "6\n1 0 1\nrrddlluu\n1 3 1\nrrddlluu",
            "6\n1 1 1\nrrddlluu\n2 2 2\nbbddffuu",
            "6\n0 0 0\nrrbbllff\n0 0 3\nrrddlluu",
            "5\n0 0 0\nrrddlluu\n0 0 3\nrdlu",
            "6\n1 0 1\ndddrrbuuullf\n0 1 0\nrrbbbllfff"
        ],
        SOL_BANDS_3,
        "# Bands 3 — CodeVita Season 12 Round 2\n\n## Approach\n1. Trace both closed 3D loops in `(ly, y, x)` verifying bounds `[0, S)` and disjoint vertex sets.\n2. Compute the exact topological **Gauss Linking Number** of the two closed 3D polylines using solid angles over all segment pairs `(e_i, e_j)` (`abs(round(Lk)) > 0` implies interlocked -> `Impossible`).\n3. Count pairs of cells sharing `(ly, x)` with `y_1 < y_2` and vice versa, outputting the maximum.\n\n## Complexity\n- Time: `O(L1 * L2)`.\n- Space: `O(L1 + L2)`."
    )

    save_problem(
        "cv247", "maximum-strength", "Maximum Strength", "MEDIUM",
        ["CodeVita Round 2", "CodeVita Season 12 Round 2", "Graphs & Trees", "Matrices & Grids"],
        (
            "Hari and his opponent are navigating an `N x M` shark-infested ocean grid from start cell `'S'` to destination cell `'D'` moving 4-directionally.\n\n"
            "You are given two `N x M` matrices:\n"
            "1. **Shark Strength Matrix:** Each cell holds shark strength (`0..200`), or `'S'` / `'D'` (strength `0`). Stepping into any cell consumes `1` unit of strength for swimming plus the shark's strength in that cell. Remaining strength must stay `>= 0`.\n"
            "2. **Time Matrix:** Each cell specifies the time cost incurred when stepping into that cell.\n\n"
            "Find the **minimum time** path to reach `'D'`, breaking ties by **maximizing remaining strength**. If no path preserves non-negative strength, print `Not Possible`."
        ),
        (
            "Line 1: `N M`.\n"
            "Next `N` lines: `M` space-separated tokens (integers, `'S'`, or `'D'`) for shark strength.\n"
            "Next `N` lines: `M` space-separated integers for travel time.\n"
            "Last line: integer `K`, initial strength."
        ),
        "Print `<Time> <RemainingStrength>`, or `Not Possible`.",
        "3 <= N, M <= 100\n0 <= shark <= 200\n0 <= time <= 1000\n5 <= K <= 10000",
        [
            {"input": "3 4\n0 1 4 3\nS 1 1 2\n1 2 5 D\n10 6 5 9\n0 5 4 9\n2 3 7 8\n10", "expectedOutput": "26 2", "explanation": "Path (1,0)->(1,1)->(1,2)->(1,3)->(2,3) takes time 26 with 2 strength remaining."},
            {"input": "3 4\n0 3 5 1\n2 S 4 D\n2 1 8 1\n5 10 2 12\n4 0 5 11\n2 7 7 8\n5", "expectedOutput": "Not Possible", "explanation": "Every path to D drops strength below 0."}
        ],
        [
            "3 3\nS 0 0\n9 9 0\n9 9 D\n0 2 2\n5 5 2\n5 5 2\n10",
            "3 3\nS 0 0\n9 9 0\n9 9 D\n0 2 2\n5 5 2\n5 5 2\n3",
            "3 3\nS 2 1\n1 5 1\n1 1 D\n0 3 3\n3 1 3\n3 3 3\n10",
            "3 3\nS 1 1\n1 1 1\n1 1 D\n0 10 10\n1 10 10\n1 1 1\n10",
            "4 4\nS 1 1 1\n2 10 10 1\n2 10 10 1\n2 2 2 D\n0 4 4 4\n1 10 10 4\n1 10 10 4\n1 1 1 1\n12",
            "3 4\nS 0 0 0\n1 2 3 4\n0 0 0 D\n0 5 5 5\n1 1 1 1\n1 1 1 1\n8",
            "3 3\nD 1 1\n1 5 1\n1 1 S\n1 2 3\n4 5 6\n7 8 0\n7",
            "3 3\nS 5 5\n5 5 5\n5 5 D\n0 1 1\n1 1 1\n1 1 1\n10"
        ],
        SOL_MAXIMUM_STRENGTH,
        "# Maximum Strength — CodeVita Season 12 Round 2\n\n## Approach\nRun bi-criteria Dijkstra ordered by `(total_time, -remaining_strength)`. Because states pop in non-decreasing order of `total_time`, any state arriving at `(r, c)` later with `strength <= max_s[r][c]` is strictly dominated by an earlier faster-or-equal and stronger-or-equal visit and can be pruned.\n\n## Complexity\n- Time: `O(N * M * K_distinct)` bounded cleanly by dominance pruning.\n- Space: `O(N * M)`."
    )

    save_problem(
        "cv248", "min-office-hours", "Min Office Hours", "MEDIUM",
        ["CodeVita Round 2", "CodeVita Season 12 Round 2", "Strings & Parsing", "Simulation & Bit Manipulation"],
        (
            "An organization logs employee swipe events (`enters` / `exits`) across work rooms (`room1`, `room2`, ...), `cafeteria*`, and `pantry*` on a single day (log lines may appear out of chronological order).\n\n"
            "Actual work time counts **only** minutes spent inside work rooms (`room*`), ignoring cafeterias and pantries. However, employees sometimes tailgate, resulting in missing or mismatched room entries/exits (e.g., entering `room6` and exiting `room4`, or missing an entry/exit).\n\n"
            "Verify whether the manager's suspected employee genuinely spent the least work time among all employees:\n"
            "- `Cannot be determined`: if any employee has incomplete/mismatched room swipe logs (or suspect has no valid work log).\n"
            "- `Yes`: if all room logs are valid and the suspect's work time equals the minimum across all employees.\n"
            "- `No`: otherwise."
        ),
        (
            "Line 1: integer `N` (number of log entries).\n"
            "Next `N` lines: `<EmployeeID> <enters|exits> <location> <H:MMAM|PM>`.\n"
            "Last line: integer `SuspectID`."
        ),
        "Print `Yes`, `No`, or `Cannot be determined`.",
        "5 < N < 200\n10 < EmployeeID < 1000",
        [
            {"input": "10\n101 enters cafeteria1 9:01AM\n101 exits cafeteria1 10:17AM\n154 enters room5 9:15AM\n153 exits room4 11:40AM\n153 enters pantry2 2:00PM\n101 enters room4 12:01PM\n154 exits room5 1:05PM\n153 exits pantry2 4:00PM\n153 enters room4 10:16AM\n101 exits room4 1:25PM\n153", "expectedOutput": "Yes", "explanation": "Both 101 and 153 worked 84 minutes, matching the minimum; suspect 153 is Yes."},
            {"input": "10\n101 enters cafeteria1 9:01AM\n101 exits cafeteria1 10:17AM\n154 enters room5 9:15AM\n153 exits room4 11:20AM\n153 enters pantry2 2:00PM\n101 enters room6 12:01PM\n154 exits room5 1:05PM\n153 exits pantry2 4:00PM\n153 enters room4 10:16AM\n101 exits room4 1:49PM\n153", "expectedOutput": "Cannot be determined", "explanation": "Employee 101 entered room6 and exited room4 (tailgating), so work time cannot be determined."}
        ],
        [
            "6\n11 enters room1 9:00AM\n11 exits room1 10:00AM\n12 enters room1 9:00AM\n12 exits room1 11:00AM\n13 enters cafeteria1 9:00AM\n13 exits cafeteria1 5:00PM\n13",
            "6\n11 enters room1 9:00AM\n11 exits room1 10:00AM\n12 enters room1 9:00AM\n12 exits room1 11:00AM\n13 enters room2 9:00AM\n13 exits room2 9:30AM\n12",
            "6\n11 enters room1 11:30AM\n11 exits room1 1:30PM\n12 enters room1 12:00PM\n12 exits room1 12:45PM\n13 enters room2 9:00AM\n13 exits room2 10:30AM\n12",
            "6\n11 enters room1 12:00AM\n11 exits room1 1:00AM\n12 enters room1 12:00PM\n12 exits room1 2:00PM\n13 enters room1 3:00PM\n13 exits room1 4:30PM\n11",
            "6\n11 exits room1 10:00AM\n11 enters room1 9:00AM\n12 enters room2 9:00AM\n12 exits room2 9:30AM\n12 enters pantry1 10:00AM\n12 exits pantry1 11:00AM\n12",
            "6\n11 enters room1 9:00AM\n12 enters room1 9:00AM\n12 exits room1 10:00AM\n13 enters room2 9:00AM\n13 exits room2 11:00AM\n11 enters pantry1 12:00PM\n12",
            "6\n20 enters room1 8:15AM\n20 exits room1 9:00AM\n21 enters room2 8:00AM\n21 exits room2 8:45AM\n22 enters room3 8:00AM\n22 exits room3 9:30AM\n20",
            "6\n20 enters room1 9:00AM\n20 exits room1 10:00AM\n21 enters room1 9:00AM\n21 exits room1 9:30AM\n22 enters room1 9:00AM\n22 exits room1 10:15AM\n99"
        ],
        SOL_MIN_OFFICE_HOURS,
        "# Min Office Hours — CodeVita Season 12 Round 2\n\n## Approach\nParse 12-hour timestamps to minutes since midnight and sort events chronologically per employee. Validate that every `room*` entry matches an immediate subsequent `exits` of the exact same room name without unclosed or overlapping room visits. Sum valid room intervals per employee and check whether the suspect matches the minimum.\n\n## Complexity\n- Time: `O(N log N)`.\n- Space: `O(N)`."
    )

    save_problem(
        "cv249", "chess-key", "Chess Key", "HARD",
        ["CodeVita Round 2", "CodeVita Season 12 Round 2", "Recursion & Backtracking", "Simulation & Bit Manipulation"],
        (
            "On a standard `8 x 8` chessboard (`A`-`H` columns, `1`-`8` rows), you are given up to 3 pieces of the same color: at most one each of Queen (`Q`), Rook (`R`), and Bishop (`B`).\n\n"
            "At each ply (half-move), **one** piece currently on the board moves according to standard chess sliding rules without passing through or landing on any square occupied by another piece.\n\n"
            "Compute the total number of distinct chessboard configurations achievable **after exactly `d` plies**."
        ),
        (
            "Line 1: space-separated piece positions in `<Type><Col><Row>` format (e.g., `QA3 RB3`).\n"
            "Line 2: integer `d`, ply depth."
        ),
        "Single integer representing the number of unique board positions achievable after `d` plies.",
        "0 < d < 5\nUp to 3 pieces (Q, R, B).",
        [
            {"input": "QA3 RB3\n1", "expectedOutput": "27", "explanation": "Queen has 14 unblocked squares and Rook has 13, yielding 27 unique boards."},
            {"input": "QA3\n2", "expectedOutput": "64", "explanation": "In 2 plies, a lone Queen can reach all 64 squares (including returning to A3)."},
            {"input": "QA3 RB3\n2", "expectedOutput": "388", "explanation": "Expanding all 27 depth-1 boards by one further move produces 388 unique configurations."}
        ],
        [
            "QA1\n1",
            "RA1\n1",
            "BA1\n1",
            "RA1\n2",
            "BA1\n2",
            "QA3 RB3 BC3\n1",
            "QH8 RA1 BD4\n2",
            "QA1 RH8\n2"
        ],
        SOL_CHESS_KEY,
        "# Chess Key — CodeVita Season 12 Round 2\n\n## Approach\nPerform breadth-first level expansion for `d` plies using a `set` of canonical board states at each depth. On each ply, slide each piece along its legal rays until hitting a board boundary or another occupied square.\n\n## Complexity\n- Time: `O(d * |States_d| * 28)`.\n- Space: `O(|States_d|)`."
    )

    # Season 11 Round 2
    save_problem(
        "cv250", "christmas-tower", "Christmas Tower", "MEDIUM",
        ["CodeVita Round 2", "CodeVita Season 11 Round 2", "Dynamic Programming", "Greedy Algorithms"],
        (
            "Daiwik has an infinite supply of 5 types of blocks with given integer heights and wants to build a tower of exact height `L` using the **maximum possible number of blocks**.\n\n"
            "If constructing exact height `L` is impossible, print `Impossible`. Otherwise, print the distinct block heights used in descending order of their frequency in an optimal tower (breaking ties in ascending order of block height)."
        ),
        (
            "Line 1: integer `L`, target tower height.\n"
            "Line 2: 5 space-separated integers denoting the block heights."
        ),
        "Space-separated block heights ordered by descending frequency (ascending height on ties), or `Impossible`.",
        "1 <= L <= 10^4\n1 <= block height <= 10^3",
        [
            {"input": "13\n2 7 3 4 9", "expectedOutput": "2 3", "explanation": "2*5 + 3*1 = 13 uses 6 blocks (maximum); height 2 (freq 5) precedes height 3 (freq 1)."},
            {"input": "19\n2 4 6 8 10", "expectedOutput": "Impossible", "explanation": "Even block heights cannot sum to odd height 19."}
        ],
        [
            "10\n2 3 5 7 11",
            "1\n2 3 4 5 6",
            "15\n3 5 6 7 8",
            "20\n4 6 8 10 12",
            "7\n1 2 3 4 5",
            "100\n7 11 13 17 19",
            "25\n4 8 12 16 20",
            "50\n3 7 11 15 19"
        ],
        SOL_CHRISTMAS_TOWER,
        "# Christmas Tower — CodeVita Season 11 Round 2\n\n## Approach\nUnbounded Knapsack DP maximizing block count `dp[h] = max(dp[h], dp[h - b] + 1)`. Sort block heights ascending before reconstructing the trace so ties naturally favor smaller heights first (`rem -= b` whenever `dp[rem] == dp[rem - b] + 1`), then sort distinct used heights by `(-freq[h], h)`.\n\n## Complexity\n- Time: `O(5 * L)`.\n- Space: `O(L)`."
    )

    save_problem(
        "cv251", "clash-of-clans", "Clash of Clans", "MEDIUM",
        ["CodeVita Round 2", "CodeVita Season 11 Round 2", "Dynamic Programming"],
        (
            "You are assembling an army for a raid in Clash of Clans. There are `N` troop types, each with damage per second `D[i]`, barrack space `S[i]`, and category `C[i]`.\n\n"
            "You may pick **at most one troop from each category**, and total barrack space must not exceed `B`. Maximize total damage per second."
        ),
        (
            "Line 1: space-separated integers `D[i]`.\n"
            "Line 2: space-separated integers `S[i]`.\n"
            "Line 3: space-separated integers `C[i]`.\n"
            "Line 4: integer `B`, barrack capacity."
        ),
        "Single integer representing the maximum achievable damage per second.",
        "1 <= length <= 100\n1 <= categories <= 20\n1 <= B <= sum(S)",
        [
            {"input": "8 9 4 9 1 8 1 5 6 8\n2 5 7 2 3 4 5 9 3 8\n4 2 2 3 4 3 2 1 2 1\n10", "expectedOutput": "26", "explanation": "Choosing category 4 (D=8,S=2), category 2 (D=9,S=5), category 3 (D=9,S=2) gives 26 within size 9 <= 10."},
            {"input": "6 8 2 1 5 1 2 2 3 10\n5 9 2 2 1 2 2 3 3 4\n1 3 4 4 3 1 2 2 3 4\n10", "expectedOutput": "21", "explanation": "Picking category 1 (6,5), category 3 (5,1), category 4 (10,4) gives 21 in size 10."}
        ],
        [
            "10 20 30\n5 5 5\n1 1 1\n10",
            "10 20 30\n4 5 6\n1 2 3\n10",
            "5 10 15 20\n2 3 4 5\n1 2 1 2\n7",
            "100 50 40 30\n10 5 5 5\n1 2 3 4\n15",
            "7 8 9 10 11\n3 4 5 6 7\n1 2 3 4 5\n12",
            "15 25 10 30 20\n3 6 2 7 5\n1 1 2 2 3\n10",
            "12 14 16 18\n4 5 6 7\n1 1 2 2\n5",
            "50\n10\n1\n10"
        ],
        SOL_CLASH_OF_CLANS,
        "# Clash of Clans — CodeVita Season 11 Round 2\n\n## Approach\nGroup troops by category `C[i]` and run **Multiple-Choice (Grouped) 0/1 Knapsack** DP over barrack capacity `0..B` so at most one troop per group is selected.\n\n## Complexity\n- Time: `O(N * B)`.\n- Space: `O(B)`."
    )

    save_problem(
        "cv252", "getaway-gala", "Getaway Gala", "MEDIUM",
        ["CodeVita Round 2", "CodeVita Season 11 Round 2", "Strings & Parsing", "Simulation & Bit Manipulation"],
        (
            "Employees stand in a row for a lucky draw conducted in two elimination phases:\n"
            "1. **Mirror Word Elimination (case-insensitive):** Form a string `S` from the first letter of every remaining name left-to-right. Repeatedly find the leftmost name whose inclusion completes a palindromic substring of length `>= 2` in `S`, and eliminate that employee until `S` contains no palindromic substrings of length `>= 2`.\n"
            "2. **Interval Elimination:** Starting from the front of the remaining list, cyclically eliminate every `N`-th person until one winner remains.\n\n"
            "Print the winning employee's name in its original casing."
        ),
        (
            "Line 1: space-separated employee names.\n"
            "Line 2: integer `N`."
        ),
        "Winning employee name in original casing.",
        "1 <= employees <= 1000\n1 <= N <= 1000\n1 <= length of name <= 10",
        [
            {"input": "Janu gita sana gopi jaslin Tony Ritu Naina sonu Neha\n2", "expectedOutput": "Janu", "explanation": "gopi and Neha form mirror-word palindromes and are removed; interval N=2 elimination leaves Janu."},
            {"input": "Vishal ram Vina veda Lekha Rahul Keerthi\n1", "expectedOutput": "Keerthi", "explanation": "Vina, veda, and Rahul are eliminated via palindromes; removing every 1st person from {Vishal, ram, Lekha, Keerthi} leaves Keerthi."}
        ],
        [
            "Alice Bob Charlie\n2",
            "Alice Anna Bob\n1",
            "Aarav Bhanu Chitra Dev Esha\n3",
            "Hari Giri Siri Gopi Hima\n2",
            "Ravi Rahul Rohit Rakesh\n2",
            "Samira\n5",
            "Anil Bimal Charan Anil Bimal\n4",
            "Zoya Yash Xena Waseem\n10"
        ],
        SOL_GETAWAY_GALA,
        "# Getaway Gala — CodeVita Season 11 Round 2\n\n## Approach\nSimulate Phase 1 by scanning `j` from `1` to `len(S)-1` for the earliest index completing any palindrome substring `S[i..j]` (`i < j`), popping `names[j]` until palindrome-free. Then simulate Josephus cyclic removal `idx = (idx + N - 1) % len(names)` until one name remains.\n\n## Complexity\n- Time: `O(K^3)` where `K <= 1000` (instant in practice).\n- Space: `O(K)`."
    )

    save_problem(
        "cv253", "substring-quest", "SubString Quest", "MEDIUM",
        ["CodeVita Round 2", "CodeVita Season 11 Round 2", "Strings & Parsing", "Greedy Algorithms"],
        (
            "Raju is given two case-sensitive strings `S1` and `S2`. He must partition `S1` into the **fewest possible contiguous substrings** such that every substring appears as a contiguous substring of `S2` in either its original or reversed order.\n\n"
            "When multiple minimum partitions exist, maximize the length of the current leftmost substring greedily.\n\n"
            "Print the partitioned substrings joined by `'|'`, or `Impossible` if `S1` cannot be partitioned."
        ),
        (
            "Line 1: string `S1`.\n"
            "Line 2: string `S2`."
        ),
        "Partitioned string separated by `'|'`, or `Impossible`.",
        "1 <= |S1|, |S2| <= 10000\nCase-sensitive letters only.",
        [
            {"input": "VaisHnavI\nVIvekanandaJasHnavi", "expectedOutput": "V|a|i|sHnav|I", "explanation": "Each piece appears forward or reversed in S2."},
            {"input": "sudHanShu\nqniwprvAvnaHSsH", "expectedOutput": "Impossible", "explanation": "Character 'u' is missing from S2."}
        ],
        [
            "vanaja\nrvanpnaja",
            "abc\ncba",
            "abacaba\nabac",
            "HelloWorld\nddlroWolleH",
            "CodeVita\natiVedoC",
            "XYZ\nxyZ",
            "aaaa\naa",
            "abracadabra\narbadacarba"
        ],
        SOL_SUBSTRING_QUEST,
        "# SubString Quest — CodeVita Season 11 Round 2\n\n## Approach\nBecause any substring of a valid match is also valid, greedy longest-prefix matching at the current cursor `i` is optimal for minimizing the total number of pieces while simultaneously maximizing each leftmost piece. Check `sub in s2 or sub in s2[::-1]`.\n\n## Complexity\n- Time: `O(|S1| * |S2|)` worst-case (fast using built-in C substring search).\n- Space: `O(|S2|)`."
    )

if __name__ == "__main__":
    main()
