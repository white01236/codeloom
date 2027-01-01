q = int(input())
stack, mins = [], []
out = []
for _ in range(q):
    op = input().split()
    if op[0] == "push":
        x = int(op[1])
        stack.append(x)
        mins.append(x if not mins else min(x, mins[-1]))
    elif op[0] == "pop":
        if stack:
            stack.pop()
            mins.pop()
    elif op[0] == "min":
        out.append(str(mins[-1]) if mins else "error")
print("\n".join(out))
