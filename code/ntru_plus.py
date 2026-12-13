import hashlib
import hmac
import os

from params import PARAMS
from polynomial import poly_add, poly_sub, poly_scalar_mul
from ntt import ntt, intt, ntt_mul, ntt_inv
from encoding import poly_to_bytes, bytes_to_poly
from sampling import sample_poly_cbd
from sotp import sotp_encode, sotp_decode


def center_lift(val, q):
    val %= q
    if val > q // 2:
        val -= q
    return val


def mod3_from_centered(poly, n, q):
    res = [0] * n
    for i in range(n):
        c = center_lift(poly[i], q)
        rem = c % 3
        if rem == 2:
            res[i] = q - 1
        else:
            res[i] = rem
    return res


def shake256_bytes(data, out_len):
    xof = hashlib.shake_256()
    xof.update(data)
    return xof.digest(out_len)


def keygen(param_name="NTRU+768", seed=None):
    p = PARAMS[param_name]
    n, q = p["n"], p["q"]

    if seed is None:
        seed = os.urandom(64)
    elif len(seed) < 64:
        raise ValueError("Довжина seed для keygen має бути не менше 64 байт")

    coins_fg = seed[:32]
    z = seed[32:64]

    nonce = 0
    while True:
        f_prime = sample_poly_cbd(coins_fg, nonce, n, q)
        g = sample_poly_cbd(coins_fg, nonce + 1, n, q)
        nonce = (nonce + 2) & 0xFF

        f = poly_scalar_mul(f_prime, 3, n, q)
        f[0] = (f[0] + 1) % q

        F_ntt = ntt(f, n, q)
        G_ntt = ntt(g, n, q)
        try:
            F_inv_ntt = ntt_inv(F_ntt, n, q)
            ntt_inv(G_ntt, n, q)
            break
        except ValueError:
            continue

    G_ntt = ntt(g, n, q)
    three_G_ntt = poly_scalar_mul(G_ntt, 3, n, q)
    H_ntt = ntt_mul(three_G_ntt, F_inv_ntt, n, q)

    pk = poly_to_bytes(H_ntt, n, q)
    pk_hash = hashlib.sha3_256(pk).digest()
    f_bytes = poly_to_bytes(F_ntt, n, q)

    sk = f_bytes + pk + pk_hash + z
    return pk, sk


def _pke_encrypt(pk_ntt, msg, coins, n, q):
    r = sample_poly_cbd(coins, 0, n, q)
    r_bytes = poly_to_bytes(r, n, q)
    u = shake256_bytes(r_bytes, n // 8)

    e = sotp_encode(msg, u, n, q)

    R_ntt = ntt(r, n, q)
    E_ntt = ntt(e, n, q)

    HR_ntt = ntt_mul(pk_ntt, R_ntt, n, q)
    C_ntt = poly_add(HR_ntt, E_ntt, n, q)
    return poly_to_bytes(C_ntt, n, q)


def encaps(pk, param_name="NTRU+768", msg=None):
    p = PARAMS[param_name]
    n, q = p["n"], p["q"]

    if len(pk) != p["pk_size"]:
        raise ValueError(f"Неправильний розмір публічного ключа: очікувалося {p['pk_size']} байт")

    if msg is None:
        msg = os.urandom(n // 8)
    elif len(msg) != n // 8:
        raise ValueError(f"Неправильний розмір повідомлення: очікувалося {n // 8} байт")

    pk_hash = hashlib.sha3_256(pk).digest()
    buf = hashlib.sha3_512(msg + pk_hash).digest()
    shared_key = buf[:32]
    coins = buf[32:64]

    pk_ntt = bytes_to_poly(pk, n, q)
    ct = _pke_encrypt(pk_ntt, msg, coins, n, q)
    return ct, shared_key


def decaps(sk, ct, param_name="NTRU+768"):
    p = PARAMS[param_name]
    n, q = p["n"], p["q"]
    poly_bytes_len = 3 * n // 2

    expected_sk_len = 2 * poly_bytes_len + 64
    if len(sk) != expected_sk_len:
        raise ValueError(f"Неправильний розмір секретного ключа: очікувалося {expected_sk_len} байт")
    if len(ct) != p["ct_size"]:
        raise ValueError(f"Неправильний розмір шифротексту: очікувалося {p['ct_size']} байт")

    f_bytes = sk[:poly_bytes_len]
    pk = sk[poly_bytes_len:2 * poly_bytes_len]
    pk_hash = sk[2 * poly_bytes_len:2 * poly_bytes_len + 32]
    z = sk[2 * poly_bytes_len + 32:]

    k_reject = hashlib.sha3_256(z + ct).digest()

    try:
        F_ntt = bytes_to_poly(f_bytes, n, q)
        H_ntt = bytes_to_poly(pk, n, q)
        C_ntt = bytes_to_poly(ct, n, q)
    except ValueError:
        return k_reject

    CF_ntt = ntt_mul(C_ntt, F_ntt, n, q)
    cf = intt(CF_ntt, n, q)
    e_rec = mod3_from_centered(cf, n, q)

    try:
        H_inv_ntt = ntt_inv(H_ntt, n, q)
    except ValueError:
        return k_reject

    E_rec_ntt = ntt(e_rec, n, q)
    C_minus_E_ntt = poly_sub(C_ntt, E_rec_ntt, n, q)
    R_rec_ntt = ntt_mul(C_minus_E_ntt, H_inv_ntt, n, q)
    r_rec = intt(R_rec_ntt, n, q)

    r_rec_bytes = poly_to_bytes(r_rec, n, q)
    u_rec = shake256_bytes(r_rec_bytes, n // 8)
    try:
        msg_rec = sotp_decode(e_rec, u_rec, n, q)
    except ValueError:
        return k_reject

    buf = hashlib.sha3_512(msg_rec + pk_hash).digest()
    k_cand = buf[:32]
    coins_cand = buf[32:64]

    ct_check = _pke_encrypt(H_ntt, msg_rec, coins_cand, n, q)
    if hmac.compare_digest(ct, ct_check):
        return k_cand
    return k_reject


def main():
    for name in PARAMS:
        pk, sk = keygen(name)
        ct, k_sender = encaps(pk, name)
        k_receiver = decaps(sk, ct, name)
        assert k_sender == k_receiver, f"Спільні ключі не збігаються для {name}!"

        tampered_ct = bytes([ct[0] ^ 0xFF]) + ct[1:]
        k_tampered = decaps(sk, tampered_ct, name)
        assert k_tampered != k_sender, f"Система не відхилила пошкоджений шифротекст для {name}!"

        print(f"{name}: KeyGen, Encaps та Decaps успішні (розмір pk={len(pk)} Б, ct={len(ct)} Б)")


if __name__ == "__main__":
    main()