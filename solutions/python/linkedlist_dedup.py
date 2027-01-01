n = int(input())
vals = list(map(int, input().split())) if n else []
out = []
for v in vals:
    if not out or out[-1] != v:
        out.append(v)
print(" ".join(map(str, out)))
