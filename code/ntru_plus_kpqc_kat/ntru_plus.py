import hashlib
import hmac
import os

from params import PARAMS
from polynomial import poly_add, poly_sub, poly_scalar_mul
from ntt import ntt, intt, ntt_mul, ntt_inv
from encoding import poly_to_bytes, bytes_to_poly
from sampling import sample_poly_cbd, cbd1_from_bytes
from sotp import sotp_encode, sotp_decode


def hash_f(pk):
    return hashlib.shake_256(b"\x00" + pk).digest(32)


def hash_g(r_bytes, n):
    return hashlib.shake_256(b"\x01" + r_bytes).digest(n // 4)


def hash_h(msg_plus_pk_hash, n):
    return hashlib.shake_256(b"\x02" + msg_plus_pk_hash).digest(32 + n // 4)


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
        res[i] = (q - 1) if rem == 2 else rem
    return res


def keygen(param_name="NTRU+768", rand_func=os.urandom):
    p = PARAMS[param_name]
    n, q = p["n"], p["q"]

    while True:
        coins = rand_func(32)
        f_prime = sample_poly_cbd(coins, n, q)
        f = poly_scalar_mul(f_prime, 3, n, q)
        f[0] = (f[0] + 1) % q
        F_ntt = ntt(f, n, q)
        try:
            F_inv_ntt = ntt_inv(F_ntt, n, q)
            break
        except ValueError:
            continue

    while True:
        coins = rand_func(32)
        g_prime = sample_poly_cbd(coins, n, q)
        g = poly_scalar_mul(g_prime, 3, n, q)
        G_ntt = ntt(g, n, q)
        try:
            G_inv_ntt = ntt_inv(G_ntt, n, q)
            break
        except ValueError:
            continue

    H_ntt = ntt_mul(G_ntt, F_inv_ntt, n, q)
    H_inv_ntt = ntt_mul(F_ntt, G_inv_ntt, n, q)

    pk = poly_to_bytes(H_ntt, n, q)
    sk = poly_to_bytes(F_ntt, n, q) + poly_to_bytes(H_inv_ntt, n, q) + hash_f(pk)
    return pk, sk


def _pke_encrypt(H_ntt, msg, r_buf, n, q):
    r = cbd1_from_bytes(r_buf, n, q)
    R_ntt = ntt(r, n, q)

    r_ntt_bytes = poly_to_bytes(R_ntt, n, q)
    u_buf = hash_g(r_ntt_bytes, n)

    e = sotp_encode(msg, u_buf, n, q)
    E_ntt = ntt(e, n, q)

    HR_ntt = ntt_mul(H_ntt, R_ntt, n, q)
    C_ntt = poly_add(HR_ntt, E_ntt, n, q)
    return poly_to_bytes(C_ntt, n, q)


def encaps(pk, param_name="NTRU+768", rand_func=os.urandom):
    p = PARAMS[param_name]
    n, q = p["n"], p["q"]

    if len(pk) != p["pk_size"]:
        raise ValueError(f"Неправильний розмір публічного ключа: очікувалося {p['pk_size']} байт")

    H_ntt = bytes_to_poly(pk, n, q)
    coins = rand_func(n // 8)

    msg_in = coins + hash_f(pk)
    buf0 = hash_h(msg_in, n)
    shared_key = buf0[:32]
    r_buf = buf0[32:]

    ct = _pke_encrypt(H_ntt, coins, r_buf, n, q)
    return ct, shared_key


def decaps(sk, ct, param_name="NTRU+768"):
    p = PARAMS[param_name]
    n, q = p["n"], p["q"]
    poly_bytes_len = 3 * n // 2
    zero_key = b"\x00" * 32

    if len(sk) != p["sk_size"] or len(ct) != p["ct_size"]:
        return zero_key

    f_bytes = sk[:poly_bytes_len]
    hinv_bytes = sk[poly_bytes_len:2 * poly_bytes_len]
    pk_hash = sk[2 * poly_bytes_len:]

    try:
        C_ntt = bytes_to_poly(ct, n, q)
        F_ntt = bytes_to_poly(f_bytes, n, q)
        H_inv_ntt = bytes_to_poly(hinv_bytes, n, q)
    except ValueError:
        return zero_key

    CF_ntt = ntt_mul(C_ntt, F_ntt, n, q)
    cf = intt(CF_ntt, n, q)
    e_rec = mod3_from_centered(cf, n, q)

    E_rec_ntt = ntt(e_rec, n, q)
    C_minus_E_ntt = poly_sub(C_ntt, E_rec_ntt, n, q)
    R_rec_ntt = ntt_mul(C_minus_E_ntt, H_inv_ntt, n, q)

    r_ntt_bytes = poly_to_bytes(R_rec_ntt, n, q)
    u_buf = hash_g(r_ntt_bytes, n)

    try:
        msg_rec = sotp_decode(e_rec, u_buf, n, q)
    except ValueError:
        return zero_key

    buf2 = hash_h(msg_rec + pk_hash, n)
    k_cand = buf2[:32]
    r_buf_cand = buf2[32:]

    r0 = cbd1_from_bytes(r_buf_cand, n, q)
    R0_ntt = ntt(r0, n, q)
    r0_ntt_bytes = poly_to_bytes(R0_ntt, n, q)

    if hmac.compare_digest(r_ntt_bytes, r0_ntt_bytes):
        return k_cand
    return zero_key