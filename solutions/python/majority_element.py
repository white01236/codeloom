n = int(input())
vals = list(map(int, input().split()))
cnt, cand = 0, None
for v in vals:
    if cnt == 0:
        cand, cnt = v, 1
    elif v == cand:
        cnt += 1
    else:
        cnt -= 1
print(cand)
