import hashlib
import os
import time

from params import PARAMS
from ntru_plus import keygen, encaps, decaps


def verify_kat_determinism(repeats=10):
    print("Перевірка детермінованості та тестових векторів (KAT)...")
    for name in PARAMS:
        n = PARAMS[name]["n"]
        for i in range(repeats):
            seed = hashlib.sha3_512(f"{name}_seed_{i}".encode()).digest()
            msg = hashlib.shake_256(f"{name}_msg_{i}".encode()).digest(n // 8)

            pk1, sk1 = keygen(name, seed=seed)
            pk2, sk2 = keygen(name, seed=seed)
            if pk1 != pk2 or sk1 != sk2:
                raise ValueError(f"Порушено детермінованість KeyGen для {name}")

            ct1, k1 = encaps(pk1, name, msg=msg)
            ct2, k2 = encaps(pk1, name, msg=msg)
            if ct1 != ct2 or k1 != k2:
                raise ValueError(f"Порушено детермінованість Encaps для {name}")

            k_dec = decaps(sk1, ct1, name)
            if k_dec != k1:
                raise ValueError(f"Помилка Decaps на тестовому векторі для {name}")

            bad_ct = bytearray(ct1)
            bad_ct[-1] ^= 0x01
            k_bad = decaps(sk1, bytes(bad_ct), name)
            if k_bad == k1 or len(k_bad) != 32:
                raise ValueError(f"Не спрацював захист IND-CCA2 для {name}")

    print("Усі детерміновані тести та перевірки коректності пройдено успішно!\n")


def measure_kem_performance(repeats=25):
    results = []
    for name, p in PARAMS.items():
        print(f"Вимірювання швидкодії KEM для {name} ({repeats} ітерацій)...")
        t_keygen = 0.0
        t_encaps = 0.0
        t_decaps = 0.0

        pk_len = 0
        sk_len = 0
        ct_len = 0

        for _ in range(repeats):
            start = time.perf_counter()
            pk, sk = keygen(name)
            t_keygen += time.perf_counter() - start

            start = time.perf_counter()
            ct, k_send = encaps(pk, name)
            t_encaps += time.perf_counter() - start

            start = time.perf_counter()
            k_recv = decaps(sk, ct, name)
            t_decaps += time.perf_counter() - start

            if k_send != k_recv:
                raise ValueError(f"Невідповідність ключів під час бенчмарку {name}")

            pk_len = len(pk)
            sk_len = len(sk)
            ct_len = len(ct)

        results.append({
            "name": name,
            "keygen_ms": (t_keygen / repeats) * 1000,
            "encaps_ms": (t_encaps / repeats) * 1000,
            "decaps_ms": (t_decaps / repeats) * 1000,
            "pk_size": pk_len,
            "sk_size": sk_len,
            "ct_size": ct_len,
            "sec_classical": p["sec_classical"],
            "sec_quantum": p["sec_quantum"],
        })
    return results


def print_performance_table(results):
    print("\nШВИДКОДІЯ ОПЕРАЦІЙ NTRU+ KEM")
    print(f"{'Набір параметрів':<16}"
          f"{'KeyGen, мс':>14}"
          f"{'Encaps, мс':>14}"
          f"{'Decaps, мс':>14}"
          f"{'Загалом, мс':>15}")
    print("-" * 73)
    for r in results:
        total = r["keygen_ms"] + r["encaps_ms"] + r["decaps_ms"]
        print(f"{r['name']:<16}"
              f"{r['keygen_ms']:>14.3f}"
              f"{r['encaps_ms']:>14.3f}"
              f"{r['decaps_ms']:>14.3f}"
              f"{total:>15.3f}")


def print_sizes_table(results):
    print("\nРОЗМІРИ КЛЮЧІВ, ШИФРОТЕКСТІВ ТА РІВНІ СТІЙКОСТІ")
    print(f"{'Набір параметрів':<16}"
          f"{'PK, байт':>12}"
          f"{'SK, байт':>12}"
          f"{'CT, байт':>12}"
          f"{'SS, байт':>10}"
          f"{'Клас./Квант. біт':>20}")
    print("-" * 82)
    for r in results:
        sec_str = f"{r['sec_classical']} / {r['sec_quantum']}"
        print(f"{r['name']:<16}"
              f"{r['pk_size']:>12}"
              f"{r['sk_size']:>12}"
              f"{r['ct_size']:>12}"
              f"{32:>10}"
              f"{sec_str:>20}")


def main():
    verify_kat_determinism(repeats=10)
    results = measure_kem_performance(repeats=25)
    print_performance_table(results)
    print_sizes_table(results)


if __name__ == "__main__":
    main()