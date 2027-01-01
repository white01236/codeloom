n = int(input())
parent = list(map(int, input().split()))
best = 0
for i in range(1, n + 1):
    depth, cur = 0, i
    while cur != -1:
        depth += 1
        cur = parent[cur - 1]
    best = max(best, depth)
print(best)
