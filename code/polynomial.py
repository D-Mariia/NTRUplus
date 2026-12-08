def poly_add(a, b, n, q):
    c = []
    for i in range(n):
        c.append((a[i] + b[i]) % q)
    return c


def poly_sub_raw(a, b, q):
    n = max(len(a), len(b))
    a = a + [0] * (n - len(a))
    b = b + [0] * (n - len(b))
    c = []
    for i in range(n):
        c.append((a[i] - b[i]) % q)
    return c


def poly_sub(a, b, n, q):
    c = poly_sub_raw(a, b, q)
    return poly_reduce(c, n, q)


def poly_reduce(a, n, q):
    c = a.copy()
    for i in range(len(c) - 1, n - 1, -1):
        c[i - n // 2] = (c[i - n // 2] + c[i]) % q
        c[i - n] = (c[i - n] - c[i]) % q
    c = c[:n]
    c = c + [0] * (n - len(c))
    return c


def poly_mul_raw(a, b, q):
    c = [0] * (len(a) + len(b) - 1)
    for i in range(len(a)):
        for j in range(len(b)):
            c[i + j] = (c[i + j] + a[i] * b[j]) % q
    return c


def poly_mul(a, b, n, q):
    c = poly_mul_raw(a, b, q)
    return poly_reduce(c, n, q)


def poly_scalar_mul(a, k, n, q):
    c = []
    for i in range(n):
        c.append((k * a[i]) % q)
    return c


def poly_trim(a):
    c = a.copy()
    while len(c) > 1 and c[-1] == 0:
        c.pop()
    return c


def mod_inv(a, q):
    return pow(a, -1, q)


def poly_divmod(a, b, q):
    r = poly_trim(a)
    b = poly_trim(b)
    if b == [0]:
        raise ZeroDivisionError("Division by zero")
    s = [0] * max(1, len(r) - len(b) + 1)
    while len(r) >= len(b) and r != [0]:
        k = len(r) - len(b)
        t = r[-1] * mod_inv(b[-1], q) % q
        s[k] = t
        for i in range(len(b)):
            r[i + k] = (r[i + k] - t * b[i]) % q
        r = poly_trim(r)
    return s, r


def poly_extended_gcd(a, b, q):
    a = poly_trim(a)
    b = poly_trim(b)
    u0 = [1]
    u1 = [0]
    v0 = [0]
    v1 = [1]
    while b != [0]:
        s, r = poly_divmod(a, b, q)
        u = poly_sub_raw(u0, poly_mul_raw(s, u1, q), q)
        v = poly_sub_raw(v0, poly_mul_raw(s, v1, q), q)
        a = b
        b = r
        u0 = u1
        u1 = u
        v0 = v1
        v1 = v
    return a, u0, v0


def poly_inv(a, n, q):
    p = [0] * (n + 1)
    p[0] = 1
    p[n // 2] = q - 1
    p[n] = 1
    d, u, v = poly_extended_gcd(a, p, q)
    if len(d) != 1 or d[0] == 0:
        raise ValueError("Inverse does not exist")
    u = poly_scalar_mul(u, mod_inv(d[0], q), len(u), q)
    u = poly_reduce(u, n, q)
    return u

