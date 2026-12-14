import argparse
from params import PARAMS
from ntru_plus import keygen, encaps, decaps


def run_demo(param_name="NTRU+768"):
    p = PARAMS[param_name]
    print(f"Демонстрація роботи KEM {param_name}")
    print(f"Параметри кільця: n = {p['n']}, q = {p['q']}, інерційний степінь d = {p['d']}")
    print(f"Заявлена стійкість: {p['sec_classical']} біт (класична) / {p['sec_quantum']} біт (квантова)\n")

    pk, sk = keygen(param_name)
    print(f"[1] KeyGen: згенеровано PK ({len(pk)} Б) та SK ({len(sk)} Б)")
    print(f"    PK (перші 16 Б): {pk[:16].hex()}...")

    ct, shared_key_sender = encaps(pk, param_name)
    print(f"[2] Encaps: сформовано шифротекст CT ({len(ct)} Б)")
    print(f"    Спільний ключ відправника (SS): {shared_key_sender.hex()}")

    shared_key_receiver = decaps(sk, ct, param_name)
    print(f"[3] Decaps: відновлений ключ (SS):  {shared_key_receiver.hex()}")
    assert shared_key_sender == shared_key_receiver, "Помилка: ключі не збігаються!"
    print("    Результат: спільні секретні ключі повністю збігаються\n")

    tampered_ct = bytearray(ct)
    tampered_ct[0] ^= 0x01
    rejected_key = decaps(sk, bytes(tampered_ct), param_name)
    print(f"[4] Перевірка IND-CCA2 (змінено 1 біт у CT):")
    print(f"    Повернутий ключ при пошкодженому CT: {rejected_key.hex()}")
    assert rejected_key == b"\x00" * 32 and rejected_key != shared_key_sender
    print("    Результат: модифікований шифротекст успішно відхилено\n")


def main():
    choices = list(PARAMS.keys()) + ["all"]
    parser = argparse.ArgumentParser(description="Демонстрація роботи постквантового KEM NTRU+")
    parser.add_argument(
        "param",
        nargs="?",
        default="NTRU+768",
        choices=choices,
        help="Набір параметрів (NTRU+768, NTRU+864, NTRU+1152 або all)"
    )
    args = parser.parse_args()

    targets = list(PARAMS.keys()) if args.param == "all" else [args.param]
    for name in targets:
        run_demo(name)


if __name__ == "__main__":
    main()