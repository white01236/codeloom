rows, cols = map(int, input().split())
min_r, min_c, max_r, max_c = 10**9, 10**9, -1, -1
for r in range(rows):
    for c, v in enumerate(map(int, input().split())):
        if v == 1:
            min_r, min_c = min(min_r, r), min(min_c, c)
            max_r, max_c = max(max_r, r), max(max_c, c)
if max_r < 0:
    print(-1)
else:
    print(min_r, min_c, max_r, max_c)
