n = int(input())
nums = list(map(int, input().split()))
slow = 0                    # 下一个非零元素的落点
for fast in range(n):
    if nums[fast] != 0:
        nums[slow] = nums[fast]
        slow += 1
for i in range(slow, n):    # 尾部补零
    nums[i] = 0
print(" ".join(map(str, nums)))
