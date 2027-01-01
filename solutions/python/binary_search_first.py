n, x = map(int, input().split())
vals = list(map(int, input().split()))
lo, hi, ans = 0, n - 1, -1
while lo <= hi:
    mid = (lo + hi) // 2
    if vals[mid] >= x:
        if vals[mid] == x:
            ans = mid
        hi = mid - 1
    else:
        lo = mid + 1
print(ans)
