from polynomial import mod_inv, poly_extended_gcd, poly_divmod

Q = 3457
OMEGA = 2734
RINV = mod_inv(1 << 16, Q)

_ZETAS_MONT_768 = [
    -147, -1033, -682, -248, -708, 682, 1, -722,
    -723, -257, -1124, -867, -256, 1484, 1262, -1590,
    1611, 222, 1164, -1346, 1716, -1521, -357, 395,
    -455, 639, 502, 655, -699, 541, 95, -1577,
    -1241, 550, -44, 39, -820, -216, -121, -757,
    -348, 937, 893, 387, -603, 1713, -1105, 1058,
    1449, 837, 901, 1637, -569, -1617, -1530, 1199,
    50, -830, -625, 4, 176, -156, 1257, -1507,
    -380, -606, 1293, 661, 1428, -1580, -565, -992,
    548, -800, 64, -371, 961, 641, 87, 630,
    675, -834, 205, 54, -1081, 1351, 1413, -1331,
    -1673, -1267, -1558, 281, -1464, -588, 1015, 436,
    223, 1138, -1059, -397, -183, 1655, 559, -1674,
    277, 933, 1723, 437, -1514, 242, 1640, 432,
    -1583, 696, 774, 1671, 927, 514, 512, 489,
    297, 601, 1473, 1130, 1322, 871, 760, 1212,
    -312, -352, 443, 943, 8, 1250, -100, 1660,
    -31, 1206, -1341, -1247, 444, 235, 1364, -1209,
    361, 230, 673, 582, 1409, 1501, 1401, 251,
    1022, -1063, 1053, 1188, 417, -1391, -27, -1626,
    1685, -315, 1408, -1248, 400, 274, -1543, 32,
    -1550, 1531, -1367, -124, 1458, 1379, -940, -1681,
    22, 1709, -275, 1108, 354, -1728, -968, 858,
    1221, -218, 294, -732, -1095, 892, 1588, -779
]

_ZETAS_MONT_864 = [
    -147, -1033, -1265, 708, 460, 1265, -467, 727,
    556, 1307, -773, -161, 1200, -1612, 570, 1529,
    1135, -556, 1120, 298, -822, -1556, -93, 1463,
    532, -377, -909, 58, -392, -450, 1722, 1236,
    -486, -491, -1569, -1078, 36, 1289, -1443, 1628,
    1664, -725, -952, 99, -1020, 353, -599, 1119,
    592, 839, 1622, 652, 1244, -783, -1085, -726,
    566, -284, -1369, -1292, 268, -391, 781, -172,
    96, -1172, 211, 737, 473, -445, -234, 264,
    -1536, 1467, -676, -1542, -170, 635, -705, -1332,
    -658, 831, -1712, 1311, 1488, -881, 1087, -1315,
    1245, -75, 791, -6, -875, -697, -70, -1162,
    287, -767, -945, 1598, -882, 1261, 206, 654,
    -1421, -81, 716, -1251, 838, -1300, 1035, -104,
    966, -558, -61, -1704, 404, -899, 862, -1593,
    -1460, -37, 1266, 965, -1584, -1404, -265, -942,
    905, 1195, -619, 787, 118, 576, 286, -1475,
    -194, 928, 1229, -1032, 1608, 1111, -1669, 642,
    -1323, 163, 309, 981, -557, -258, 232, -1680,
    -1657, -1233, 144, 1699, 311, -1060, 578, 1298,
    -403, 1607, 1074, -148, 447, -1568, 1142, -402,
    -1412, -623, 855, 365, -98, -244, 407, 1225,
    416, 683, -105, 1714, -1019, 1061, 1163, 638,
    798, 1493, -351, 396, -542, -9, 1616, -139,
    -987, -482, 889, 238, -1513, 466, -1089, -101,
    849, -426, 1589, 1487, 671, 1459, -776, 255,
    -1014, 1144, 472, -1153, -325, 1519, -26, -1123,
    324, 1230, 1547, -593, -428, 1192, 1072, -1564,
    688, -333, 1023, -1686, 841, 824, -71, 1587,
    522, -323, 1148, 389, 1231, 384, 1343, 169,
    628, -1329, -1056, -936, 24, -293, 1523, -300,
    -1654, 891, -962, -67, 179, -1177, 844, -509,
    -1677, -1565, -549, -1508, 1191, -280, -43, 669,
    -746, 753, 770, -1046, 1711, 1438, 690, 1083,
    1062, 1727, -883, 553, 1670, 66, 825, -133,
    -1586, 637, -680, -917, 644, -372, -1193, -1136
]

_ZETAS_MONT_1152 = [
     -147, -1033, -1265,   708,   460,  1265,  -467,   727,
      556,  1307,  -773,  -161,  1200, -1612,   570,  1529,
     1135,  -556,  1120,   298,  -822, -1556,   -93,  1463,
      532,  -377,  -909,    58,  -392,  -450,  1722,  1236,
     -486,  -491, -1569, -1078,    36,  1289, -1443,  1628,
     1664,  -725,  -952,    99, -1020,   353,  -599,  1119,
      592,   839,  1622,   652,  1244,  -783, -1085,  -726,
      566,  -284, -1369, -1292,   268,  -391,   781,  -172,
       96, -1172,   211,   737,   473,  -445,  -234,   264,
    -1536,  1467,  -676, -1542,  -170,   635,  -705, -1332,
     -658,   831, -1712,  1311,  1488,  -881,  1087, -1315,
     1245,   -75,   791,    -6,  -875,  -697,   -70, -1162,
      287,  -767,  -945,  1598,  -882,  1261,   206,   654,
    -1421,   -81,   716, -1251,   838, -1300,  1035,  -104,
      966,  -558,   -61, -1704,   404,  -899,   862, -1593,
    -1460,   -37,  1266,   965, -1584, -1404,  -265,  -942,
      905,  1195,  -619,   787,   118,   576,   286, -1475,
     -194,   928,  1229, -1032,  1608,  1111, -1669,   642,
    -1323,   163,   309,   981,  -557,  -258,   232, -1680,
    -1657, -1233,   144,  1699,   311, -1060,   578,  1298,
     -403,  1607,  1074,  -148,   447, -1568,  1142,  -402,
    -1412,  -623,   855,   365,   -98,  -244,   407,  1225,
      416,   683,  -105,  1714, -1019,  1061,  1163,   638,
      798,  1493,  -351,   396,  -542,    -9,  1616,  -139,
     -987,  -482,   889,   238, -1513,   466, -1089,  -101,
      849,  -426,  1589,  1487,   671,  1459,  -776,   255,
    -1014,  1144,   472, -1153,  -325,  1519,   -26, -1123,
      324,  1230,  1547,  -593,  -428,  1192,  1072, -1564,
      688,  -333,  1023, -1686,   841,   824,   -71,  1587,
      522,  -323,  1148,   389,  1231,   384,  1343,   169,
      628, -1329, -1056,  -936,    24,  -293,  1523,  -300,
    -1654,   891,  -962,   -67,   179, -1177,   844,  -509,
    -1677, -1565,  -549, -1508,  1191,  -280,   -43,   669,
     -746,   753,   770, -1046,  1711,  1438,   690,  1083,
     1062,  1727,  -883,   553,  1670,    66,   825,  -133,
    -1586,   637,  -680,  -917,   644,  -372, -1193, -1136
]


def _from_mont_table(table):
    return [(x * RINV) % Q for x in table]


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


_ZETAS_CACHE = {
    576: _generate_zetas_from_tree(576, Q),
    768: _from_mont_table(_ZETAS_MONT_768),
    864: _from_mont_table(_ZETAS_MONT_864),
    1152: _from_mont_table(_ZETAS_MONT_1152),
}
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
    if d == 3:
        a0, a1, a2 = a[0] % q, a[1] % q, a[2] % q
        b0 = (a0 * a0 - c * a1 * a2) % q
        b1 = (c * a2 * a2 - a0 * a1) % q
        b2 = (a1 * a1 - a0 * a2) % q
        det = (a0 * b0 + c * (a1 * b2 + a2 * b1)) % q
        if det == 0:
            raise ValueError("Обернений елемент не існує")
        det_inv = mod_inv(det, q)
        return [(b0 * det_inv) % q, (b1 * det_inv) % q, (b2 * det_inv) % q]

    if d == 4:
        a0, a1, a2, a3 = a[0] % q, a[1] % q, a[2] % q, a[3] % q
        t0 = (a0 * a0 + c * a2 * a2 - c * (2 * a1 * a3)) % q
        t1 = (2 * a0 * a2 - a1 * a1 - c * a3 * a3) % q
        det = (t0 * t0 - c * t1 * t1) % q
        if det == 0:
            raise ValueError("Обернений елемент не існує")
        det_inv = mod_inv(det, q)
        inv_t0 = (t0 * det_inv) % q
        inv_t1 = (-t1 * det_inv) % q
        return [
            (a0 * inv_t0 + c * a2 * inv_t1) % q,
            (-(a1 * inv_t0 + c * a3 * inv_t1)) % q,
            (a2 * inv_t0 + a0 * inv_t1) % q,
            (-(a3 * inv_t0 + a1 * inv_t1)) % q,
        ]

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