n = int(input())
nums = list(map(int, input().split()))
target = int(input())
seen = {}
for i, v in enumerate(nums):
    if target - v in seen:
        j = seen[target - v]
        print(min(i, j), max(i, j))
        break
    seen[v] = i
