def bytes_to_bits(data):
    bits = []
    for byte in data:
        for j in range(8):
            bits.append((byte >> j) & 1)
    return bits


def bits_to_bytes(bits):
    if len(bits) % 8 != 0:
        raise ValueError("Кількість бітів має бути кратною 8")
    out = bytearray()
    for i in range(0, len(bits), 8):
        byte = 0
        for j in range(8):
            byte |= (bits[i + j] & 1) << j
        out.append(byte)
    return bytes(out)


def sotp_encode(msg, u, n, q):
    expected_bytes = n // 8
    if len(msg) != expected_bytes or len(u) != expected_bytes:
        raise ValueError(f"Очікувалися масиви довжини {expected_bytes} байт")

    m_bits = bytes_to_bits(msg)
    u_bits = bytes_to_bits(u)

    poly_e = [0] * n
    for i in range(n):
        val = (u_bits[i] - m_bits[i]) % q
        poly_e[i] = val

    return poly_e


def sotp_decode(poly_e, u, n, q):
    expected_bytes = n // 8
    if len(poly_e) != n or len(u) != expected_bytes:
        raise ValueError("Неправильна довжина вхідних даних для декодування SOTP")

    u_bits = bytes_to_bits(u)
    m_bits = [0] * n
    weight = 0

    for i in range(n):
        c = poly_e[i] % q
        if c == 0:
            e_signed = 0
        elif c == 1:
            e_signed = 1
            weight += 1
        elif c == q - 1:
            e_signed = -1
            weight += 1
        else:
            raise ValueError("Помилка декодування SOTP: коефіцієнт не належить {-1, 0, 1}")

        m_bit = (u_bits[i] - e_signed) & 1
        if (u_bits[i] - m_bit) != e_signed:
            raise ValueError("Помилка декодування SOTP: порушено узгодженість бітів")

        m_bits[i] = m_bit

    return bits_to_bytes(m_bits)


def main():
    import os
    from params import PARAMS

    for name, p in PARAMS.items():
        n, q = p["n"], p["q"]
        msg = os.urandom(n // 8)
        u = os.urandom(n // 8)

        encoded_poly = sotp_encode(msg, u, n, q)
        decoded_msg = sotp_decode(encoded_poly, u, n, q)

        assert decoded_msg == msg, f"Повідомлення не збігається після декодування для {name}"
        print(f"{name}: кодування та декодування SOTP успішні (розмір повідомлення: {len(msg)} байт)")


if __name__ == "__main__":
    main()