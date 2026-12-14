from sampling import cbd1_from_bytes


def sotp_encode(msg, buf, n, q):
    half = n // 8
    if len(msg) != half or len(buf) != n // 4:
        raise ValueError(f"Очікувалися msg={half} Б та buf={n // 4} Б")

    tmp = bytearray(n // 4)
    for i in range(half):
        tmp[i] = buf[i] ^ msg[i]
    for i in range(half, n // 4):
        tmp[i] = buf[i]

    return cbd1_from_bytes(bytes(tmp), n, q)


def sotp_decode(poly_e, buf, n, q):
    half = n // 8
    if len(poly_e) != n or len(buf) != n // 4:
        raise ValueError("Неправильна довжина вхідних даних для декодування SOTP")

    msg = bytearray(half)
    fail = 0

    for i in range(half):
        t0 = buf[i + half]
        t1 = 0
        for j in range(8):
            e_val = poly_e[8 * i + j] % q
            if e_val == q - 1:
                e_signed = -1
            elif e_val in (0, 1):
                e_signed = e_val
            else:
                raise ValueError("Помилка декодування SOTP: коефіцієнт не в {-1, 0, 1}")

            t2 = (t0 & 1) + e_signed
            if t2 not in (0, 1):
                fail = 1
            t1 ^= (t2 & 1) << j
            t0 >>= 1

        msg[i] = t1 ^ buf[i]

    if fail:
        raise ValueError("Помилка декодування SOTP: порушено узгодженість бітів")

    return bytes(msg)