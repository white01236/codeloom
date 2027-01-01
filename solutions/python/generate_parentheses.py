n = int(input())
out = []

def dfs(s, open_cnt, close_cnt):
    if len(s) == 2 * n:
        out.append(s)
        return
    if open_cnt < n:
        dfs(s + "(", open_cnt + 1, close_cnt)
    if close_cnt < open_cnt:
        dfs(s + ")", open_cnt, close_cnt + 1)

dfs("", 0, 0)
print("\n".join(out))
