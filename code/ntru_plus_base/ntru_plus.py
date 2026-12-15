import hashlib
import hmac
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from params import PARAMS
from polynomial import poly_add, poly_sub, poly_scalar_mul
from ntt import ntt, intt, ntt_mul, ntt_inv
from encoding import poly_to_bytes, bytes_to_poly
from sampling import cbd1_from_bytes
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


def xof_bytes(seed_32, out_len):
    if len(seed_32) != 32:
        raise ValueError("Ключ для AES256-CTR має бути довжиною 32 байти")
    cipher = Cipher(algorithms.AES(seed_32), modes.CTR(b"\x00" * 16))
    encryptor = cipher.encryptor()
    return encryptor.update(b"\x00" * out_len) + encryptor.finalize()


def hash_h(msg_bytes, n):
    digest = hashlib.sha512(msg_bytes).digest()
    k = digest[:32]
    r_bytes = xof_bytes(digest[32:64], n // 4)
    return k, r_bytes


def hash_g(r_encoded_bytes, n):
    digest = hashlib.sha256(r_encoded_bytes).digest()
    return xof_bytes(digest, n // 4)


def keygen(param_name="NTRU+768", seed=None):
    p = PARAMS[param_name]
    n, q = p["n"], p["q"]

    if seed is None:
        seed = os.urandom(32)
    elif len(seed) < 32:
        raise ValueError("Довжина seed для keygen має бути не менше 32 байт")

    d = seed[:32]
    while True:
        buf = xof_bytes(d, n // 2)
        f_prime = cbd1_from_bytes(buf[:n // 4], n, q)
        g_prime = cbd1_from_bytes(buf[n // 4:], n, q)

        f = poly_scalar_mul(f_prime, 3, n, q)
        f[0] = (f[0] + 1) % q
        g = poly_scalar_mul(g_prime, 3, n, q)

        f_hat = ntt(f, n, q)
        g_hat = ntt(g, n, q)
        try:
            f_inv_hat = ntt_inv(f_hat, n, q)
            h_hat = ntt_mul(g_hat, f_inv_hat, n, q)
            h_inv_hat = ntt_inv(h_hat, n, q)
            break
        except ValueError:
            d = hashlib.sha256(d).digest()

    pk = poly_to_bytes(h_hat, n, q)
    sk = poly_to_bytes(f_hat, n, q) + poly_to_bytes(h_inv_hat, n, q)
    return pk, sk


def encaps(pk, param_name="NTRU+768", msg=None):
    p = PARAMS[param_name]
    n, q = p["n"], p["q"]

    if len(pk) != p["pk_size"]:
        raise ValueError(f"Неправильний розмір pk: очікувалося {p['pk_size']} байт")

    if msg is None:
        msg = os.urandom(n // 8)
    elif len(msg) != n // 8:
        raise ValueError(f"Неправильний розмір msg: очікувалося {n // 8} байт")

    shared_key, r_bytes = hash_h(msg, n)
    r = cbd1_from_bytes(r_bytes, n, q)

    h_hat = bytes_to_poly(pk, n, q)
    r_hat = ntt(r, n, q)

    b_bytes = hash_g(poly_to_bytes(r_hat, n, q), n)
    m_poly = sotp_encode(msg, b_bytes, n, q)
    m_hat = ntt(m_poly, n, q)

    hr_hat = ntt_mul(h_hat, r_hat, n, q)
    c_hat = poly_add(hr_hat, m_hat, n, q)
    ct = poly_to_bytes(c_hat, n, q)
    return ct, shared_key


def decaps(sk, ct, param_name="NTRU+768"):
    p = PARAMS[param_name]
    n, q = p["n"], p["q"]
    poly_bytes_len = 3 * n // 2

    if len(sk) != p["sk_size"]:
        raise ValueError(f"Неправильний розмір sk: очікувалося {p['sk_size']} байт")
    if len(ct) != p["ct_size"]:
        raise ValueError(f"Неправильний розмір ct: очікувалося {p['ct_size']} байт")

    f_hat = bytes_to_poly(sk[:poly_bytes_len], n, q)
    h_inv_hat = bytes_to_poly(sk[poly_bytes_len:], n, q)
    c_hat = bytes_to_poly(ct, n, q)

    cf_hat = ntt_mul(c_hat, f_hat, n, q)
    cf = intt(cf_hat, n, q)
    m_poly = mod3_from_centered(cf, n, q)

    m_hat = ntt(m_poly, n, q)
    c_minus_m_hat = poly_sub(c_hat, m_hat, n, q)
    r_hat = ntt_mul(c_minus_m_hat, h_inv_hat, n, q)
    r_rec = intt(r_hat, n, q)

    b_bytes = hash_g(poly_to_bytes(r_hat, n, q), n)
    try:
        msg_rec = sotp_decode(m_poly, b_bytes, n, q)
    except ValueError:
        return b"\x00" * 32

    k_cand, r_prime_bytes = hash_h(msg_rec, n)
    r_prime = cbd1_from_bytes(r_prime_bytes, n, q)

    r_rec_bytes = poly_to_bytes(r_rec, n, q)
    r_prime_poly_bytes = poly_to_bytes(r_prime, n, q)

    if hmac.compare_digest(r_rec_bytes, r_prime_poly_bytes):
        return k_cand
    return b"\x00" * 32