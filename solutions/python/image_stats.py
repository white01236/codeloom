rows, cols = map(int, input().split())
total, mx = 0, None
count = rows * cols
for _ in range(rows):
    for v in map(int, input().split()):
        total += v
        if mx is None or v > mx:
            mx = v
print(total, f"{total / count:.1f}", mx)
