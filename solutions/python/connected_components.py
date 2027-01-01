rows, cols = map(int, input().split())
grid = [list(map(int, input().split())) for _ in range(rows)]
visited = [[False] * cols for _ in range(rows)]
count = 0
for r in range(rows):
    for c in range(cols):
        if grid[r][c] == 1 and not visited[r][c]:
            count += 1
            stack = [(r, c)]
            visited[r][c] = True
            while stack:
                rr, cc = stack.pop()
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = rr + dr, cc + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1 and not visited[nr][nc]:
                        visited[nr][nc] = True
                        stack.append((nr, nc))
print(count)
