n = int(input())
vals = sorted(map(int, input().split()))
used = [False] * n
path, out = [], []

def dfs():
    if len(path) == n:
        out.append(" ".join(map(str, path)))
        return
    for i, v in enumerate(vals):
        if not used[i]:
            used[i] = True
            path.append(v)
            dfs()
            path.pop()
            used[i] = False

dfs()
print("\n".join(out))
