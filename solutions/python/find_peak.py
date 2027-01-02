n = int(input())
nums = list(map(int, input().split()))
lo, hi = 0, n - 1             # 闭区间 [lo, hi]；lo == hi 时即峰值
while lo < hi:
    mid = (lo + hi) // 2      # mid < hi，故 mid+1 <= n-1 不越界
    if nums[mid] < nums[mid + 1]:   # 上升段，峰在右侧
        lo = mid + 1
    else:                            # 峰是 mid 或在左侧
        hi = mid
print(lo)
