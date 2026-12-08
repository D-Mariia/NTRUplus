def poly_add(a, b, n, q):
    c = []
    for i in range(n):
        c.append((a[i] + b[i]) % q)
    return c


def poly_sub(a, b, n, q):
    c = []
    for i in range(n):
        c.append((a[i] - b[i]) % q)
    return c


def poly_reduce(a, n, q):
    c = a.copy()
    for i in range(len(c) - 1, n - 1, -1):
        c[i - n // 2] = (c[i - n // 2] + c[i]) % q
        c[i - n] = (c[i - n] - c[i]) % q
    return c[:n]


def poly_mul(a, b, n, q):
    c = [0] * (2 * n - 1)
    for i in range(n):
        for j in range(n):
            c[i + j] = (c[i + j] + a[i] * b[j]) % q
    return poly_reduce(c, n, q)


def poly_scalar_mul(a, k, n, q):
    c = []
    for i in range(n):
        c.append((k * a[i]) % q)
    return c