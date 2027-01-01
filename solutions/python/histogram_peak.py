n = int(input())
vals = list(map(int, input().split()))
hist = [0] * 256
for v in vals:
    hist[v] += 1
best = max(hist)
print(next(g for g in range(256) if hist[g] == best))
