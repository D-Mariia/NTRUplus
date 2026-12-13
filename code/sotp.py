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


def sotp_encode(msg, b_bytes, n, q):
    if len(msg) != n // 8:
        raise ValueError(f"Очікувалося повідомлення довжини {n // 8} байт")
    if len(b_bytes) != n // 4:
        raise ValueError(f"Очікувався масив випадковості B довжини {n // 4} байт")

    beta = bytes_to_bits(b_bytes)
    m_bits = bytes_to_bits(msg)

    poly_f = [0] * n
    for i in range(n):
        val = ((m_bits[i] ^ beta[i]) - beta[i + n]) % q
        poly_f[i] = val

    return poly_f


def sotp_decode(poly_f, b_bytes, n, q):
    if len(poly_f) != n or len(b_bytes) != n // 4:
        raise ValueError("Неправильна довжина вхідних даних для декодування SOTP")

    beta = bytes_to_bits(b_bytes)
    m_bits = [0] * n

    for i in range(n):
        c = poly_f[i] % q
        if c == 0:
            f_signed = 0
        elif c == 1:
            f_signed = 1
        elif c == q - 1:
            f_signed = -1
        else:
            raise ValueError("Помилка декодування SOTP: коефіцієнт не належить {-1, 0, 1}")

        xored_bit = f_signed + beta[i + n]
        if xored_bit not in (0, 1):
            raise ValueError("Помилка декодування SOTP: порушено узгодженість бітів")

        m_bits[i] = xored_bit ^ beta[i]

    return bits_to_bytes(m_bits)