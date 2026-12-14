import os
from pathlib import Path
from ntru_plus import keygen, encaps, decaps

try:
    from Crypto.Cipher import AES

    def aes256_ecb(key, block):
        return AES.new(key, AES.MODE_ECB).encrypt(block)
except ImportError:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

    def aes256_ecb(key, block):
        enc = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
        return enc.update(block) + enc.finalize()


class NIST_CTR_DRBG:
    def __init__(self, seed_48):
        if len(seed_48) != 48:
            raise ValueError("Довжина seed для NIST CTR_DRBG має становити 48 байт")
        self.key = b"\x00" * 32
        self.v = b"\x00" * 16
        self._update(seed_48)

    def _inc_v(self):
        v_arr = bytearray(self.v)
        for j in range(15, -1, -1):
            if v_arr[j] == 0xFF:
                v_arr[j] = 0x00
            else:
                v_arr[j] += 1
                break
        self.v = bytes(v_arr)

    def _update(self, provided_data=None):
        temp = bytearray()
        for _ in range(3):
            self._inc_v()
            temp.extend(aes256_ecb(self.key, self.v))
        if provided_data is not None:
            for i in range(48):
                temp[i] ^= provided_data[i]
        self.key = bytes(temp[:32])
        self.v = bytes(temp[32:48])

    def randombytes(self, xlen):
        out = bytearray()
        while len(out) < xlen:
            self._inc_v()
            block = aes256_ecb(self.key, self.v)
            take = min(16, xlen - len(out))
            out.extend(block[:take])
        self._update(None)
        return bytes(out)


def parse_rsp(filepath):
    vectors = []
    cur = {}
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                k, v = [x.strip() for x in line.split("=", 1)]
                cur[k] = int(v) if k == "count" else bytes.fromhex(v)
                if k == "ss":
                    vectors.append(cur)
                    cur = {}
    return vectors


def verify_kat_file(param_name, rsp_path):
    if not os.path.exists(rsp_path):
        print(f"[{param_name}] Файл не знайдено: {rsp_path}")
        return

    vectors = parse_rsp(rsp_path)
    print(f"[{param_name}] Перевірка {len(vectors)} векторів із {os.path.basename(rsp_path)}...")

    for vec in vectors:
        drbg = NIST_CTR_DRBG(vec["seed"])
        pk, sk = keygen(param_name, rand_func=drbg.randombytes)
        ct, ss = encaps(pk, param_name, rand_func=drbg.randombytes)
        ss_dec = decaps(sk, ct, param_name)

        assert pk == vec["pk"], f"{param_name} [count={vec['count']}]: PK не збігається!"
        assert sk == vec["sk"], f"{param_name} [count={vec['count']}]: SK не збігається!"
        assert ct == vec["ct"], f"{param_name} [count={vec['count']}]: CT не збігається!"
        assert ss == vec["ss"], f"{param_name} [count={vec['count']}]: SS (encaps) не збігається!"
        assert ss_dec == vec["ss"], f"{param_name} [count={vec['count']}]: SS (decaps) не збігається!"

    print(f"[{param_name}] УСПІХ! Усі {len(vectors)}/{len(vectors)} векторів KAT збіглися\n")


def find_and_verify(param_name):
    script_dir = Path(__file__).resolve().parent
    search_dirs = [
        script_dir / "KAT" / param_name,
        script_dir.parent.parent / "KAT" / param_name,
    ]
    for folder in search_dirs:
        if folder.exists():
            rsp_files = list(folder.glob("*.rsp"))
            if rsp_files:
                verify_kat_file(param_name, str(rsp_files[0]))
                return
    print(f"[{param_name}] Файл .rsp не знайдено")


if __name__ == "__main__":
    for name in ("NTRU+768", "NTRU+864", "NTRU+1152"):
        find_and_verify(name)