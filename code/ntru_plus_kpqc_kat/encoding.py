def poly_to_bytes(coeffs, n, q):
    if len(coeffs) != n:
        raise ValueError(f"Очікувалося {n} коефіцієнтів, отримано {len(coeffs)}")

    out = bytearray(3 * n // 2)
    for i in range(n // 2):
        t0 = coeffs[2 * i] % q
        t1 = coeffs[2 * i + 1] % q

        out[3 * i] = t0 & 0xFF
        out[3 * i + 1] = ((t0 >> 8) | (t1 << 4)) & 0xFF
        out[3 * i + 2] = (t1 >> 4) & 0xFF

    return bytes(out)


def bytes_to_poly(data, n, q):
    expected_len = 3 * n // 2
    if len(data) != expected_len:
        raise ValueError(f"Очікувалося {expected_len} байт, отримано {len(data)}")

    coeffs = [0] * n
    for i in range(n // 2):
        b0 = data[3 * i]
        b1 = data[3 * i + 1]
        b2 = data[3 * i + 2]

        t0 = (b0 | (b1 << 8)) & 0xFFF
        t1 = ((b1 >> 4) | (b2 << 4)) & 0xFFF

        if t0 >= q or t1 >= q:
            raise ValueError(f"Неканонічний коефіцієнт >= {q}: ({t0}, {t1})")

        coeffs[2 * i] = t0
        coeffs[2 * i + 1] = t1

    return coeffs