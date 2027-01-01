n, k = map(int, input().split())
vals = list(map(int, input().split()))
print(sorted(vals, reverse=True)[k - 1])
