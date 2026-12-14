import time
from params import PARAMS
from ntru_plus import keygen, encaps, decaps


def measure_mode(param_name, repeats, use_ntt):
    t_keygen = 0.0
    t_encaps = 0.0
    t_decaps = 0.0
    pk_len = sk_len = ct_len = 0

    for _ in range(repeats):
        start = time.perf_counter()
        pk, sk = keygen(param_name, use_ntt=use_ntt)
        t_keygen += time.perf_counter() - start

        start = time.perf_counter()
        ct, k_send = encaps(pk, param_name, use_ntt=use_ntt)
        t_encaps += time.perf_counter() - start

        start = time.perf_counter()
        k_recv = decaps(sk, ct, param_name, use_ntt=use_ntt)
        t_decaps += time.perf_counter() - start

        if k_send != k_recv:
            raise ValueError(f"Невідповідність ключів під час бенчмарку {param_name} (use_ntt={use_ntt})")

        pk_len, sk_len, ct_len = len(pk), len(sk), len(ct)

    return {
        "keygen_ms": (t_keygen / repeats) * 1000,
        "encaps_ms": (t_encaps / repeats) * 1000,
        "decaps_ms": (t_decaps / repeats) * 1000,
        "pk_size": pk_len,
        "sk_size": sk_len,
        "ct_size": ct_len,
    }


def main():
    repeats_ntt = 30
    repeats_poly = 5
    results = []

    for name, p in PARAMS.items():
        print(f"Вимірювання швидкодії {name} (з NTT: {repeats_ntt} ітер., без NTT: {repeats_poly} ітер.)...")
        res_ntt = measure_mode(name, repeats_ntt, use_ntt=True)
        res_poly = measure_mode(name, repeats_poly, use_ntt=False)
        results.append((name, p, res_ntt, res_poly))

    print("\nПОРІВНЯННЯ ШВИДКОДІЇ NTRU+ KEM (З NTT ТА БЕЗ NTT)")
    print(f"{'Набір':<12}"
          f"{'KeyGen NTT':>13}"
          f"{'KeyGen R_q':>13}"
          f"{'Encaps NTT':>13}"
          f"{'Encaps R_q':>13}"
          f"{'Decaps NTT':>13}"
          f"{'Decaps R_q':>13}"
          f"{'Прискор.':>11}")
    print("-" * 101)

    for name, _, r_ntt, r_poly in results:
        tot_ntt = r_ntt["keygen_ms"] + r_ntt["encaps_ms"] + r_ntt["decaps_ms"]
        tot_poly = r_poly["keygen_ms"] + r_poly["encaps_ms"] + r_poly["decaps_ms"]
        speedup = tot_poly / tot_ntt
        print(f"{name:<12}"
              f"{r_ntt['keygen_ms']:>12.2f}мс"
              f"{r_poly['keygen_ms']:>12.2f}мс"
              f"{r_ntt['encaps_ms']:>12.2f}мс"
              f"{r_poly['encaps_ms']:>12.2f}мс"
              f"{r_ntt['decaps_ms']:>12.2f}мс"
              f"{r_poly['decaps_ms']:>12.2f}мс"
              f"{speedup:>10.1f}x")

    print("\nРОЗМІРИ КЛЮЧІВ, ШИФРОТЕКСТІВ ТА РІВНІ СТІЙКОСТІ (СПЕЦИФІКАЦІЯ 2026)")
    print(f"{'Набір параметрів':<16}"
          f"{'PK, байт':>12}"
          f"{'SK, байт':>12}"
          f"{'CT, байт':>12}"
          f"{'SS, байт':>10}"
          f"{'Клас./Квант. біт':>20}")
    print("-" * 82)
    for name, p, r_ntt, _ in results:
        sec_str = f"{p['sec_classical']} / {p['sec_quantum']}"
        print(f"{name:<16}"
              f"{r_ntt['pk_size']:>12}"
              f"{r_ntt['sk_size']:>12}"
              f"{r_ntt['ct_size']:>12}"
              f"{32:>10}"
              f"{sec_str:>20}")


if __name__ == "__main__":
    main()