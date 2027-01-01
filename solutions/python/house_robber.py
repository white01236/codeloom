n = int(input())
vals = list(map(int, input().split()))
take, skip = 0, 0
for v in vals:
    take, skip = skip + v, max(take, skip)
print(max(take, skip))
