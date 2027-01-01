n = int(input())
intervals = sorted(tuple(map(int, input().split())) for _ in range(n))
count = 0
cur_l = cur_r = None
for l, r in intervals:
    if cur_l is None or l > cur_r:
        if cur_l is not None:
            count += 1
        cur_l, cur_r = l, r
    else:
        cur_r = max(cur_r, r)
if cur_l is not None:
    count += 1
print(count)
