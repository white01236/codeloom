a = input().strip()
b = input().strip()
i, j, carry = len(a) - 1, len(b) - 1, 0
out = []
while i >= 0 or j >= 0 or carry:
    s = carry
    if i >= 0:
        s += ord(a[i]) - 48
        i -= 1
    if j >= 0:
        s += ord(b[j]) - 48
        j -= 1
    carry, digit = divmod(s, 10)
    out.append(str(digit))
print("".join(reversed(out)))
