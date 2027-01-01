n = int(input())
a, b = 1, 2  # f(1), f(2)
if n == 1:
    print(1)
else:
    for _ in range(n - 2):
        a, b = b, a + b
    print(b)
