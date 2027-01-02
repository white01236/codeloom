n = int(input())
nums = list(map(int, input().split()))
total = sum(nums)
if total % 2 != 0:
    print("false")
else:
    target = total // 2
    dp = [False] * (target + 1)
    dp[0] = True
    for v in nums:
        for w in range(target, v - 1, -1):   # 倒序：每个数只用一次
            if dp[w - v]:
                dp[w] = True
    print("true" if dp[target] else "false")
