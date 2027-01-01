n = int(input())
h = list(map(int, input().split()))
left, right = 0, n - 1
lm, rm, water = 0, 0, 0
while left < right:
    if h[left] < h[right]:
        if h[left] >= lm:
            lm = h[left]
        else:
            water += lm - h[left]
        left += 1
    else:
        if h[right] >= rm:
            rm = h[right]
        else:
            water += rm - h[right]
        right -= 1
print(water)
