from polynomial import mod_inv, poly_extended_gcd, poly_divmod

Q = 3457
OMEGA = pow(7, (Q - 1) // 3, Q)


def block_size(n):
    if n == 864:
        return 3
    if n == 576:
        return 2
    return 4


def _get_steps(n):
    d = block_size(n)
    radix3_steps = []
    step = n // 6
    while step >= d and step % d == 0 and (step * 3) % (3 * d) == 0:
        radix3_steps.append(step)
        if step % 3 != 0 or (step // 3) % d != 0:
            break
        step //= 3

    last_r3 = radix3_steps[-1]
    radix2_steps = []
    step = last_r3 // 2
    while step >= d:
        radix2_steps.append(step)
        step //= 2

    return radix3_steps, radix2_steps


def _generate_zetas_from_tree(n, q=Q):
    m = q - 1
    exps = [m // 6, (5 * m) // 6]
    zetas = [1, pow(7, m // 6, q)]

    radix3_steps, radix2_steps = _get_steps(n)

    for _ in radix3_steps:
        next_exps = []
        for e in exps:
            e_base = e // 3
            zetas.append(pow(7, e_base, q))
            zetas.append(pow(7, (2 * e_base) % m, q))
            next_exps.append(e_base)
            next_exps.append((e_base + m // 3) % m)
            next_exps.append((e_base + (2 * m) // 3) % m)
        exps = next_exps

    for _ in radix2_steps:
        next_exps = []
        for e in exps:
            e_base = e // 2
            zetas.append(pow(7, e_base, q))
            next_exps.append(e_base)
            next_exps.append((e_base + m // 2) % m)
        exps = next_exps

    return zetas


_ZETAS_CACHE = {n: _generate_zetas_from_tree(n, Q) for n in (576, 768, 864, 1152)}
_STEPS_CACHE = {n: _get_steps(n) for n in (576, 768, 864, 1152)}


def ntt(a, n, q=Q):
    r = [x % q for x in a]
    zetas = _ZETAS_CACHE[n]
    radix3_steps, radix2_steps = _STEPS_CACHE[n]
    k = 1

    zeta = zetas[k]
    k += 1
    half = n // 2
    for i in range(half):
        t = (zeta * r[i + half]) % q
        r[i + half] = (r[i] + r[i + half] - t) % q
        r[i] = (r[i] + t) % q

    for step in radix3_steps:
        for start in range(0, n, 3 * step):
            z0 = zetas[k]
            z1 = zetas[k + 1]
            k += 2
            for i in range(start, start + step):
                t0 = (z0 * r[i + step]) % q
                t1 = (z1 * r[i + 2 * step]) % q
                t2 = (OMEGA * (t0 - t1)) % q
                r[i + 2 * step] = (r[i] - t0 - t2) % q
                r[i + step] = (r[i] - t1 + t2) % q
                r[i] = (r[i] + t0 + t1) % q

    for step in radix2_steps:
        for start in range(0, n, 2 * step):
            zeta = zetas[k]
            k += 1
            for i in range(start, start + step):
                t = (zeta * r[i + step]) % q
                r[i + step] = (r[i] - t) % q
                r[i] = (r[i] + t) % q

    return r


def intt(A, n, q=Q):
    r = [x % q for x in A]
    d = block_size(n)
    zetas = _ZETAS_CACHE[n]
    radix3_steps, radix2_steps = _STEPS_CACHE[n]
    k = (n // d) - 1

    for step in reversed(radix2_steps):
        for start in range(0, n, 2 * step):
            zeta = zetas[k]
            k -= 1
            for i in range(start, start + step):
                t = r[i + step]
                r[i + step] = (zeta * (t - r[i])) % q
                r[i] = (r[i] + t) % q

    for step in reversed(radix3_steps):
        for start in range(0, n, 3 * step):
            z1 = zetas[k]
            z0 = zetas[k - 1]
            k -= 2
            for i in range(start, start + step):
                t0 = (OMEGA * (r[i + step] - r[i])) % q
                t1 = (z0 * (r[i + 2 * step] - r[i] + t0)) % q
                t2 = (z1 * (r[i + 2 * step] - r[i + step] - t0)) % q
                r[i] = (r[i] + r[i + step] + r[i + 2 * step]) % q
                r[i + step] = t1
                r[i + 2 * step] = t2

    half = n // 2
    zeta = zetas[1]
    z_minus_z5_inv = mod_inv(2 * zeta - 1, q)
    n_inv = mod_inv(n // d, q)
    two_n_inv = (2 * n_inv) % q

    for i in range(half):
        t0 = (r[i] + r[i + half]) % q
        t1 = (z_minus_z5_inv * (r[i] - r[i + half])) % q
        r[i] = (n_inv * (t0 - t1)) % q
        r[i + half] = (two_n_inv * t1) % q

    return r


def base_mul(a, b, d, c, q=Q):
    result = [0] * d
    for i in range(d):
        for j in range(d):
            idx = i + j
            if idx < d:
                result[idx] += a[i] * b[j]
            else:
                result[idx - d] += c * a[i] * b[j]
    return [x % q for x in result]


def ntt_mul(A, B, n, q=Q):
    d = block_size(n)
    zetas = _ZETAS_CACHE[n]
    zetamul_idx = n // (2 * d)
    C = []
    for i in range(n // (2 * d)):
        i0 = 2 * d * i
        i1 = i0 + d
        zeta = zetas[zetamul_idx + i]
        C += base_mul(A[i0:i0 + d], B[i0:i0 + d], d, zeta, q)
        C += base_mul(A[i1:i1 + d], B[i1:i1 + d], d, (-zeta) % q, q)
    return C


def base_inv(a, d, c, q=Q):
    p = [0] * (d + 1)
    p[0] = (-c) % q
    p[d] = 1
    g, u, _ = poly_extended_gcd(a, p, q)
    if len(g) != 1 or g[0] == 0:
        raise ValueError("Обернений елемент не існує")
    k = mod_inv(g[0], q)
    u = [(x * k) % q for x in u]
    _, r = poly_divmod(u, p, q)
    r += [0] * (d - len(r))
    return r


def ntt_inv(A, n, q=Q):
    d = block_size(n)
    zetas = _ZETAS_CACHE[n]
    zetamul_idx = n // (2 * d)
    B = []
    for i in range(n // (2 * d)):
        i0 = 2 * d * i
        i1 = i0 + d
        zeta = zetas[zetamul_idx + i]
        B += base_inv(A[i0:i0 + d], d, zeta, q)
        B += base_inv(A[i1:i1 + d], d, (-zeta) % q, q)
    return B


def poly_mul_ntt(a, b, n, q=Q):
    return intt(ntt_mul(ntt(a, n, q), ntt(b, n, q), n, q), n, q)


def poly_inv_ntt(a, n, q=Q):
    return intt(ntt_inv(ntt(a, n, q), n, q), n, q)