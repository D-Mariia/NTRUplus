def poly_to_bytes(poly, n, q):
    if len(poly) != n:
        raise ValueError(f"Очікувався поліном довжини {n}, отримано {len(poly)}")

    out = bytearray(3 * n // 2)
    blocks_64 = n // 64

    for j in range(blocks_64):
        for i in range(16):
            t0 = poly[64 * j + i] % q
            t1 = poly[64 * j + i + 16] % q
            t2 = poly[64 * j + i + 32] % q
            t3 = poly[64 * j + i + 48] % q

            out[96 * j + 2 * i + 0] = t0 & 0xFF
            out[96 * j + 2 * i + 1] = ((t0 >> 8) & 0x0F) | ((t1 & 0x0F) << 4)
            out[96 * j + 2 * i + 32] = (t1 >> 4) & 0xFF
            out[96 * j + 2 * i + 33] = t2 & 0xFF
            out[96 * j + 2 * i + 64] = ((t2 >> 8) & 0x0F) | ((t3 & 0x0F) << 4)
            out[96 * j + 2 * i + 65] = (t3 >> 4) & 0xFF

    if n == 864:
        for i in range(8):
            t0 = poly[832 + i] % q
            t1 = poly[832 + i + 8] % q
            t2 = poly[832 + i + 16] % q
            t3 = poly[832 + i + 24] % q

            out[1248 + 2 * i + 0] = t0 & 0xFF
            out[1248 + 2 * i + 1] = ((t0 >> 8) & 0x0F) | ((t1 & 0x0F) << 4)
            out[1248 + 2 * i + 16] = (t1 >> 4) & 0xFF
            out[1248 + 2 * i + 17] = t2 & 0xFF
            out[1248 + 2 * i + 32] = ((t2 >> 8) & 0x0F) | ((t3 & 0x0F) << 4)
            out[1248 + 2 * i + 33] = (t3 >> 4) & 0xFF

    return bytes(out)


def bytes_to_poly(data, n, q):
    expected_len = 3 * n // 2
    if len(data) != expected_len:
        raise ValueError(f"Очікувалося {expected_len} байт, отримано {len(data)}")

    poly = [0] * n
    blocks_64 = n // 64

    for j in range(blocks_64):
        for i in range(16):
            b0 = data[96 * j + 2 * i + 0]
            b1 = data[96 * j + 2 * i + 1]
            b2 = data[96 * j + 2 * i + 32]
            b3 = data[96 * j + 2 * i + 33]
            b4 = data[96 * j + 2 * i + 64]
            b5 = data[96 * j + 2 * i + 65]

            t0 = b0 | ((b1 & 0x0F) << 8)
            t1 = (b1 >> 4) | (b2 << 4)
            t2 = b3 | ((b4 & 0x0F) << 8)
            t3 = (b4 >> 4) | (b5 << 4)

            if t0 >= q or t1 >= q or t2 >= q or t3 >= q:
                raise ValueError("Розпакований коефіцієнт виходить за межі [0, q-1]")

            poly[64 * j + i] = t0
            poly[64 * j + i + 16] = t1
            poly[64 * j + i + 32] = t2
            poly[64 * j + i + 48] = t3

    if n == 864:
        for i in range(8):
            b0 = data[1248 + 2 * i + 0]
            b1 = data[1248 + 2 * i + 1]
            b2 = data[1248 + 2 * i + 16]
            b3 = data[1248 + 2 * i + 17]
            b4 = data[1248 + 2 * i + 32]
            b5 = data[1248 + 2 * i + 33]

            t0 = b0 | ((b1 & 0x0F) << 8)
            t1 = (b1 >> 4) | (b2 << 4)
            t2 = b3 | ((b4 & 0x0F) << 8)
            t3 = (b4 >> 4) | (b5 << 4)

            if t0 >= q or t1 >= q or t2 >= q or t3 >= q:
                raise ValueError("Розпакований коефіцієнт виходить за межі [0, q-1]")

            poly[832 + i] = t0
            poly[832 + i + 8] = t1
            poly[832 + i + 16] = t2
            poly[832 + i + 24] = t3

    return poly