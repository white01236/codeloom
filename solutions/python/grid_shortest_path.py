from collections import deque
rows, cols = map(int, input().split())
grid = [list(map(int, input().split())) for _ in range(rows)]
if grid[0][0] == 0 or grid[rows - 1][cols - 1] == 0:
    print(-1)
else:
    dist = {(0, 0): 0}
    queue = deque([(0, 0)])
    while queue:
        r, c = queue.popleft()
        if (r, c) == (rows - 1, cols - 1):
            break
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1 and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                queue.append((nr, nc))
    print(dist.get((rows - 1, cols - 1), -1))
