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
