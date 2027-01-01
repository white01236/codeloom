t = int(input())
n = int(input())
vals = list(map(int, input().split()))
print(" ".join("1" if v >= t else "0" for v in vals))
