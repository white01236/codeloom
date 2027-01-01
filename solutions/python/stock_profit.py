n = int(input())
prices = list(map(int, input().split()))
best, mn = 0, prices[0]
for p in prices[1:]:
    best = max(best, p - mn)
    mn = min(mn, p)
print(best)
