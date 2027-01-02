import math

x = (2 - math.sqrt(2)) / 4

def h(p):
    if p in (0.0, 1.0):
        return 0.0
    return -p * math.log2(p) - (1 - p) * math.log2(1 - p)

alpha = math.log(2) / (-math.log(h(x)))
f = lambda t: h((1 + math.sqrt(1 - t)) / 2)
print(f'x={x:.17g}')
print(f'h(x)={h(x):.17g}')
print(f'alpha_W={alpha:.17g}')
print(f'f(1/2)={f(0.5):.17g}')
print(f'2*f(1/2)^alpha={2*f(0.5)**alpha:.17g}')
print(f'G_alpha(1.5)={1 + 0.5**alpha:.17g}')
print(f'paired_lhs_E1.5={1 + 0.5**alpha:.17g}')
