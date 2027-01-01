n, k = map(int, input().split())
vals = list(map(int, input().split()))
print(" ".join(map(str, sorted(vals)[-k:])))
