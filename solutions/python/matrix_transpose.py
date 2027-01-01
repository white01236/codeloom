rows, cols = map(int, input().split())
grid = [list(map(int, input().split())) for _ in range(rows)]
for c in range(cols):
    print(" ".join(str(grid[r][c]) for r in range(rows)))
