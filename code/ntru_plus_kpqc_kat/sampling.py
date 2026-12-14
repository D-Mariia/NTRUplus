import hashlib


def cbd1_from_bytes(buf, n, q):
    expected_len = n // 4
    if len(buf) != expected_len:
        raise ValueError(f"Очікувалося {expected_len} байт для CBD1, отримано {len(buf)}")

    half = n // 8
    poly = [0] * n
    for i in range(half):
        t0 = buf[i]
        t1 = buf[i + half]
        for j in range(8):
            a = (t0 >> j) & 1
            b = (t1 >> j) & 1
            poly[8 * i + j] = (a - b) % q

    return poly


def sample_poly_cbd(coins, n, q):
    if len(coins) != 32:
        raise ValueError("Довжина coins для CBD1 має становити 32 байти")

    buf = hashlib.shake_256(coins).digest(n // 4)
    return cbd1_from_bytes(buf, n, q)