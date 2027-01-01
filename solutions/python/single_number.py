n = int(input())
vals = list(map(int, input().split()))
x = 0
for v in vals:
    x ^= v
print(x)
