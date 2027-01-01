rows, cols = map(int, input().split())
grid = [list(map(int, input().split())) for _ in range(rows)]
for r in range(rows):
    row = []
    for c in range(cols):
        win = [grid[rr][cc]
               for rr in range(max(0, r - 1), min(rows, r + 2))
               for cc in range(max(0, c - 1), min(cols, c + 2))]
        row.append(str(sum(win) // len(win)))
    print(" ".join(row))
