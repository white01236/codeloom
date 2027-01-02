s = input().strip()
t = input().strip()
if len(s) != len(t):
    print("false")
else:
    cnt = [0] * 26
    ok = True
    for ch in s:
        cnt[ord(ch) - ord("a")] += 1
    for ch in t:
        idx = ord(ch) - ord("a")
        cnt[idx] -= 1
        if cnt[idx] < 0:          # 提前退出：t 有 s 没有的字符
            ok = False
            break
    print("true" if ok else "false")
