nir, red = map(float, input().split())
ndvi = (nir - red) / (nir + red)
if ndvi < 0:
    print("water")
elif ndvi < 0.2:
    print("bare")
elif ndvi < 0.5:
    print("urban")
else:
    print("vegetation")
