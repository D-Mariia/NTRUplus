def bytes_to_bits_avx2(buf, bit_len):
    expected_bytes = bit_len // 8
    if len(buf) != expected_bytes:
        raise ValueError(f"Очікувалося {expected_bytes} байт, отримано {len(buf)}")

    f = [0] * bit_len
    x = bit_len // 256
    y = bit_len - 256 * x

    for i in range(x):
        for j in range(8):
            offset = 32 * i + 4 * j
            t1 = int.from_bytes(buf[offset:offset + 4], "little")
            for k in range(2):
                for l in range(16):
                    f[256 * i + 16 * l + 2 * j + k] = t1 & 1
                    t1 >>= 1

    c1 = 256 * x
    c2 = 32 * x

    if y & 128:  # y_8 == 1
        for j in range(4):
            offset = c2 + 4 * j
            t1 = int.from_bytes(buf[offset:offset + 4], "little")
            for k in range(2):
                for l in range(16):
                    f[c1 + 8 * l + 2 * j + k] = t1 & 1
                    t1 >>= 1
        c1 += 128
        c2 += 16

    if y & 64:   # y_7 == 1
        for j in range(2):
            offset = c2 + 4 * j
            t1 = int.from_bytes(buf[offset:offset + 4], "little")
            for k in range(2):
                for l in range(16):
                    f[c1 + 4 * l + 2 * j + k] = t1 & 1
                    t1 >>= 1
        c1 += 64
        c2 += 8

    if y & 32:   # y_6 == 1
        t1 = int.from_bytes(buf[c2:c2 + 4], "little")
        for k in range(2):
            for l in range(16):
                f[c1 + 2 * l + k] = t1 & 1
                t1 >>= 1

    return f


def bits_to_bytes_avx2(bits):
    bit_len = len(bits)
    if bit_len % 32 != 0:
        raise ValueError("Кількість бітів має бути кратною 32")

    out = bytearray(bit_len // 8)
    x = bit_len // 256
    y = bit_len - 256 * x

    for i in range(x):
        for j in range(8):
            t1 = 0
            shift = 0
            for k in range(2):
                for l in range(16):
                    t1 |= (bits[256 * i + 16 * l + 2 * j + k] & 1) << shift
                    shift += 1
            offset = 32 * i + 4 * j
            out[offset:offset + 4] = t1.to_bytes(4, "little")

    c1 = 256 * x
    c2 = 32 * x

    if y & 128:
        for j in range(4):
            t1 = 0
            shift = 0
            for k in range(2):
                for l in range(16):
                    t1 |= (bits[c1 + 8 * l + 2 * j + k] & 1) << shift
                    shift += 1
            offset = c2 + 4 * j
            out[offset:offset + 4] = t1.to_bytes(4, "little")
        c1 += 128
        c2 += 16

    if y & 64:
        for j in range(2):
            t1 = 0
            shift = 0
            for k in range(2):
                for l in range(16):
                    t1 |= (bits[c1 + 4 * l + 2 * j + k] & 1) << shift
                    shift += 1
            offset = c2 + 4 * j
            out[offset:offset + 4] = t1.to_bytes(4, "little")
        c1 += 64
        c2 += 8

    if y & 32:
        t1 = 0
        shift = 0
        for k in range(2):
            for l in range(16):
                t1 |= (bits[c1 + 2 * l + k] & 1) << shift
                shift += 1
        out[c2:c2 + 4] = t1.to_bytes(4, "little")

    return bytes(out)


def cbd1_from_bytes(buf, n, q):
    beta = bytes_to_bits_avx2(buf, 2 * n)
    return [(beta[i] - beta[i + n]) % q for i in range(n)]