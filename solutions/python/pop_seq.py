n = int(input())
target = list(map(int, input().split()))
stack, nxt, ok = [], 1, True
for t in target:
    while nxt <= n and (not stack or stack[-1] != t):
        stack.append(nxt)
        nxt += 1
    if stack and stack[-1] == t:
        stack.pop()
    else:
        ok = False
        break
print("yes" if ok else "no")
