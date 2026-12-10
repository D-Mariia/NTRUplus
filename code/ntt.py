from polynomial import mod_inv, poly_extended_gcd, poly_divmod
def block_size(n):
    if n == 864:
        return 3
    return 2


def root_of_unity(k, q):
    return pow(7, (q - 1) // k, q)


def ntt_split(a, n, q):
    A = [0] * n
    m = n // 2
    zeta = root_of_unity(6, q)
    for i in range(m):
        A[i] = a[i] + zeta * a[i + m]
        A[i + m] = a[i] + (1 - zeta) * a[i + m]
        A[i] %= q
        A[i + m] %= q
    return A


def intt_split(A, n, q):
    a = [0] * n
    m = n // 2
    zeta = root_of_unity(6, q)
    k = mod_inv(2 * zeta - 1, q)
    for i in range(m):
        a[i + m] = (A[i] - A[i + m]) * k
        a[i + m] %= q
        a[i] = A[i] - zeta * a[i + m]
        a[i] %= q
    return a


def ntt_layers(n, q):
    d = block_size(n)
    m = n // 2
    e = (q - 1) // 6
    powers = [e, q - 1 - e]
    layers = []
    while m > d:
        if m % (3 * d) == 0:
            k = 3
        else:
            k = 2
        layers.append((m, k, powers))
        new_powers = []
        for e in powers:
            for j in range(k):
                new_powers.append(e // k + j * (q - 1) // k)
        powers = new_powers
        m //= k
    constants = []
    for e in powers:
        constants.append(pow(7, e, q))
    return layers, constants


def ntt_radix(a, k, z, q):
    n = len(a)
    m = n // k
    A = [0] * n
    w = root_of_unity(k, q)
    for j in range(k):
        t = z * pow(w, j, q)
        t %= q
        for i in range(m):
            for r in range(k):
                A[i + j * m] += a[i + r * m] * pow(t, r, q)
            A[i + j * m] %= q
    return A


def intt_radix(A, k, z, q):
    n = len(A)
    m = n // k
    a = [0] * n
    w = root_of_unity(k, q)
    w_inv = mod_inv(w, q)
    z_inv = mod_inv(z, q)
    k_inv = mod_inv(k, q)
    for r in range(k):
        for i in range(m):
            for j in range(k):
                a[i + r * m] += A[i + j * m] * pow(w_inv, j * r, q)
            a[i + r * m] *= k_inv
            a[i + r * m] *= pow(z_inv, r, q)
            a[i + r * m] %= q
    return a


def ntt(a, n, q):
    A = ntt_split(a, n, q)
    layers, constants = ntt_layers(n, q)
    for m, k, powers in layers:
        result = []
        for i in range(len(powers)):
            z = pow(7, powers[i] // k, q)
            part = A[i * m:(i + 1) * m]
            result += ntt_radix(part, k, z, q)
        A = result
    return A


def intt(A, n, q):
    a = A.copy()
    layers, constants = ntt_layers(n, q)
    for m, k, powers in reversed(layers):
        result = []
        for i in range(len(powers)):
            z = pow(7, powers[i] // k, q)
            part = a[i * m:(i + 1) * m]
            result += intt_radix(part, k, z, q)
        a = result
    return intt_split(a, n, q)


def base_mul(a, b, d, c, q):
    result = [0] * d
    for i in range(d):
        for j in range(d):
            k = i + j
            if k < d:
                result[k] += a[i] * b[j]
            else:
                result[k - d] += c * a[i] * b[j]
    for i in range(d):
        result[i] %= q
    return result


def ntt_mul(A, B, n, q):
    d = block_size(n)
    layers, constants = ntt_layers(n, q)
    C = []
    for i in range(n // d):
        a = A[i * d:(i + 1) * d]
        b = B[i * d:(i + 1) * d]
        C += base_mul(a, b, d, constants[i], q)
    return C


def base_inv(a, d, c, q):
    p = [0] * (d + 1)
    p[0] = (-c) % q
    p[d] = 1
    g, u, v = poly_extended_gcd(a, p, q)
    if len(g) != 1 or g[0] == 0:
        raise ValueError("Inverse does not exist")
    k = mod_inv(g[0], q)
    for i in range(len(u)):
        u[i] *= k
        u[i] %= q
    s, r = poly_divmod(u, p, q)
    r += [0] * (d - len(r))
    return r


def ntt_inv(A, n, q):
    d = block_size(n)
    layers, constants = ntt_layers(n, q)
    B = []
    for i in range(n // d):
        a = A[i * d:(i + 1) * d]
        B += base_inv(a, d, constants[i], q)
    return B


def poly_mul_ntt(a, b, n, q):
    A = ntt(a, n, q)
    B = ntt(b, n, q)
    C = ntt_mul(A, B, n, q)
    return intt(C, n, q)


def poly_inv_ntt(a, n, q):
    A = ntt(a, n, q)
    B = ntt_inv(A, n, q)
    return intt(B, n, q)

