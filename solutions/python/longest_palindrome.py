s = input().strip()
best_l, best_r = 0, 0
for center in range(len(s)):
    for l, r in ((center, center), (center, center + 1)):
        while l >= 0 and r < len(s) and s[l] == s[r]:
            l -= 1
            r += 1
        l += 1
        r -= 1
        if r - l > best_r - best_l:
            best_l, best_r = l, r
print(s[best_l:best_r + 1])
