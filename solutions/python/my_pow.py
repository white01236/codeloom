b, e = map(int, input().split())
MOD = 10**9 + 7
res = 1
base = b % MOD
while e > 0:
    if e & 1:                 # 当前二进制位为 1，乘入结果
        res = res * base % MOD
    base = base * base % MOD  # 底数平方：b^(2^k)
    e >>= 1
print(res)
