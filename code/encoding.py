def poly_to_bytes(poly, n, q):
    if len(poly) != n:
        raise ValueError(f"Очікувався поліном довжини {n}, отримано {len(poly)}")

    out = bytearray()
    for i in range(0, n, 2):
        c0 = poly[i] % q
        c1 = poly[i + 1] % q

        b0 = c0 & 0xFF
        b1 = ((c0 >> 8) & 0x0F) | ((c1 & 0x0F) << 4)
        b2 = (c1 >> 4) & 0xFF

        out.append(b0)
        out.append(b1)
        out.append(b2)

    return bytes(out)


def bytes_to_poly(data, n, q):
    expected_len = 3 * n // 2
    if len(data) != expected_len:
        raise ValueError(f"Очікувалося {expected_len} байт, отримано {len(data)}")

    poly = []
    for i in range(0, expected_len, 3):
        b0 = data[i]
        b1 = data[i + 1]
        b2 = data[i + 2]

        c0 = b0 | ((b1 & 0x0F) << 8)
        c1 = (b1 >> 4) | (b2 << 4)

        if c0 >= q or c1 >= q:
            raise ValueError("Розпакований коефіцієнт виходить за межі діапазону [0, q-1]")

        poly.append(c0)
        poly.append(c1)

    return poly


def main():
    from params import PARAMS
    import random

    for name, p in PARAMS.items():
        n, q = p["n"], p["q"]
        sample = [random.randint(0, q - 1) for _ in range(n)]
        packed = poly_to_bytes(sample, n, q)
        unpacked = bytes_to_poly(packed, n, q)
        assert len(packed) == p["pk_size"], f"Невірний розмір байтів для {name}"
        assert sample == unpacked, f"Помилка розпакування для {name}"
        print(f"{name}: пакування та розпакування успішні (розмір: {len(packed)} байт)")


if __name__ == "__main__":
    main()