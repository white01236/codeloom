n = int(input())
if n <= 2:
    print(0)
else:
    is_prime = [True] * n
    is_prime[0] = is_prime[1] = False
    i = 2
    while i * i < n:          # 只需筛到 sqrt(n)
        if is_prime[i]:
            for multiple in range(i * i, n, i):   # i*i 之前已被更小的质数标记
                is_prime[multiple] = False
        i += 1
    print(sum(is_prime))
