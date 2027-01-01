import sys
sys.setrecursionlimit(100000)

def merge_count(a):
    if len(a) <= 1:
        return a, 0
    mid = len(a) // 2
    left, cl = merge_count(a[:mid])
    right, cr = merge_count(a[mid:])
    merged, i, j, inv = [], 0, 0, cl + cr
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
            inv += len(left) - i
    merged += left[i:] + right[j:]
    return merged, inv

n = int(input())
vals = list(map(int, input().split()))
_, total = merge_count(vals)
print(total)
