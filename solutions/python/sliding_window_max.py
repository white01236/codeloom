from collections import deque
n, k = map(int, input().split())
vals = list(map(int, input().split()))
dq = deque()
out = []
for i, v in enumerate(vals):
    while dq and vals[dq[-1]] <= v:
        dq.pop()
    dq.append(i)
    if dq[0] <= i - k:
        dq.popleft()
    if i >= k - 1:
        out.append(str(vals[dq[0]]))
print(" ".join(out))
