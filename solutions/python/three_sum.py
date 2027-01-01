n, target = map(int, input().split())
vals = sorted(map(int, input().split()))
found = False
for i in range(n - 2):
    lo, hi = i + 1, n - 1
    need = target - vals[i]
    while lo < hi:
        s = vals[lo] + vals[hi]
        if s == need:
            found = True
            break
        if s < need:
            lo += 1
        else:
            hi -= 1
    if found:
        break
print("yes" if found else "no")
