n, x = map(int, input().split())
vals = list(map(int, input().split()))
lo, hi, ans = 0, n - 1, -1
while lo <= hi:
    mid = (lo + hi) // 2
    if vals[mid] == x:
        ans = mid
        break
    if vals[lo] <= vals[mid]:
        if vals[lo] <= x < vals[mid]:
            hi = mid - 1
        else:
            lo = mid + 1
    else:
        if vals[mid] < x <= vals[hi]:
            lo = mid + 1
        else:
            hi = mid - 1
print(ans)
