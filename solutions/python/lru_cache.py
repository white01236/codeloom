from collections import OrderedDict
c, q = map(int, input().split())
cache = OrderedDict()
out = []
for _ in range(q):
    op = input().split()
    if op[0] == "put":
        k, v = op[1], op[2]
        if k in cache:
            cache.move_to_end(k)
        cache[k] = v
        if len(cache) > c:
            cache.popitem(last=False)
    else:
        k = op[1]
        if k in cache:
            cache.move_to_end(k)
            out.append(cache[k])
        else:
            out.append("-1")
print("\n".join(out))
