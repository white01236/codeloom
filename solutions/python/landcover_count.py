n = int(input())
cnt = [0] * 5
for v in map(int, input().split()):
    cnt[v] += 1
print(cnt[1], cnt[2], cnt[3], cnt[4])
