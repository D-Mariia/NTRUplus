import hashlib


def cbd1_from_bytes(buf, n, q):
    expected_len = n // 4
    if len(buf) != expected_len:
        raise ValueError(f"Очікувалося {expected_len} байт для CBD1, отримано {len(buf)}")

    poly = [0] * n
    for i in range(expected_len):
        byte = buf[i]
        for j in range(4):
            a = (byte >> (2 * j)) & 1
            b = (byte >> (2 * j + 1)) & 1
            coeff = (a - b) % q
            poly[4 * i + j] = coeff

    return poly


def sample_poly_cbd(seed, nonce, n, q):
    if not (0 <= nonce <= 255):
        raise ValueError("Значення nonce має бути в межах від 0 до 255")

    xof = hashlib.shake_256()
    xof.update(seed)
    xof.update(bytes([nonce]))
    buf = xof.digest(n // 4)

    return cbd1_from_bytes(buf, n, q)


def main():
    import os
    from params import PARAMS

    seed = os.urandom(32)
    for name, p in PARAMS.items():
        n, q = p["n"], p["q"]
        poly = sample_poly_cbd(seed, 0, n, q)
        assert len(poly) == n, f"Неправильна довжина полінома для {name}"
        assert all(c in (0, 1, q - 1) for c in poly), f"Неприпустимі коефіцієнти для {name}"
        print(f"{name}: генерація малого полінома CBD1 успішна (довжина: {len(poly)})")


if __name__ == "__main__":
    main()