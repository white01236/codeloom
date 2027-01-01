q = int(input())
queue = []
out = []
for _ in range(q):
    op = input().split()
    if op[0] == "push":
        queue.append(int(op[1]))
    elif op[0] == "pop":
        if queue:
            out.append(str(queue.pop(0)))
        else:
            out.append("empty")
print("\n".join(out))
