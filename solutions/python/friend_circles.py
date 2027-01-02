import sys
sys.setrecursionlimit(100000)

n = int(input())
m = [list(map(int, input().split())) for _ in range(n)]
visited = [False] * n

def dfs(i):
    visited[i] = True
    for j in range(n):
        if m[i][j] == 1 and not visited[j]:
            dfs(j)

ans = 0
for i in range(n):
    if not visited[i]:
        ans += 1          # 发起一次 DFS = 发现一个新朋友圈
        dfs(i)
print(ans)
