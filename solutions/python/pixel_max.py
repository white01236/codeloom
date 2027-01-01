rows, cols = map(int, input().split())
best_val, best_r, best_c = None, 0, 0
for r in range(rows):
    for c, v in enumerate(map(int, input().split())):
        if best_val is None or v > best_val:
            best_val, best_r, best_c = v, r, c
print(best_val, best_r, best_c)
