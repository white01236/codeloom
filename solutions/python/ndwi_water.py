green, nir = map(float, input().split())
print(f"{(green - nir) / (green + nir):.2f}")
