import random
import time

from params import PARAMS
from polynomial import poly_mul, poly_inv
from ntt import poly_mul_ntt, poly_inv_ntt


def random_poly(n, q):
    a = []
    for i in range(n):
        a.append(random.randint(0, q - 1))
    return a


def compare_mul(n, q, repeats):
    time_normal = 0
    time_ntt = 0
    for i in range(repeats):
        a = random_poly(n, q)
        b = random_poly(n, q)
        start = time.perf_counter()
        c1 = poly_mul(a, b, n, q)
        time_normal += time.perf_counter() - start
        start = time.perf_counter()
        c2 = poly_mul_ntt(a, b, n, q)
        time_ntt += time.perf_counter() - start
        if c1 != c2:
            raise ValueError("Multiplication results differ")
    return time_normal / repeats, time_ntt / repeats


def compare_inv(n, q, repeats):
    time_normal = 0
    time_ntt = 0
    count = 0
    while count < repeats:
        a = random_poly(n, q)
        start = time.perf_counter()
        try:
            b1 = poly_inv(a, n, q)
        except ValueError:
            continue
        t1 = time.perf_counter() - start
        start = time.perf_counter()
        b2 = poly_inv_ntt(a, n, q)
        t2 = time.perf_counter() - start
        if b1 != b2:
            raise ValueError("Inversion results differ")
        if poly_mul(a, b2, n, q) != [1] + [0] * (n - 1):
            raise ValueError("Incorrect inverse")
        time_normal += t1
        time_ntt += t2
        count += 1
    return time_normal / repeats, time_ntt / repeats


def print_table(title, results):
    print("\n" + title)

    print(f"{'Набір параметрів':<18}"
          f"{'Без NTT, мс':>15}"
          f"{'З NTT, мс':>15}"
          f"{'Прискорення':>17}")

    for name, t1, t2 in results:
        print(f"{name:<18}"
              f"{t1 * 1000:>15.4f}"
              f"{t2 * 1000:>15.4f}"
              f"{t1 / t2:>17.2f}")


def main():
    random.seed(42)
    repeats = 25
    mul_results = []
    inv_results = []
    for name in PARAMS:
        n = PARAMS[name]["n"]
        q = PARAMS[name]["q"]
        print(f"Тестування {name}...")
        t1, t2 = compare_mul(n, q, repeats)
        mul_results.append((name, t1, t2))
        t1, t2 = compare_inv(n, q, repeats)
        inv_results.append((name, t1, t2))
    print_table("МНОЖЕННЯ ПОЛІНОМІВ", mul_results)
    print_table("ОБЕРНЕННЯ ПОЛІНОМІВ", inv_results)


if __name__ == "__main__":
    main()