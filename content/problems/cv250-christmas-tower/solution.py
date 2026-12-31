import sys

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
