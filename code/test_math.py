import random

from params import PARAMS
from polynomial import poly_add, poly_sub, poly_reduce, poly_mul, poly_inv
from ntt import ntt, intt, poly_mul_ntt, poly_inv_ntt, ntt_layers, block_size


def random_poly(n, q):
    return [random.randrange(q) for _ in range(n)]


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def test_add_sub(n, q, repeats):
    for _ in range(repeats):
        a, b = random_poly(n, q), random_poly(n, q)
        c = poly_add(a, b, n, q)
        check(c == [(x + y) % q for x, y in zip(a, b)], 'Addition')
        check(poly_sub(a, b, n, q) == [(x - y) % q for x, y in zip(a, b)], 'Subtraction')
        check(poly_sub(c, b, n, q) == a, 'Addition/subtraction identity')


def test_reduce(n, q, repeats):
    for degree, terms in [(n, {0: q-1, n//2: 1}), (3*n//2, {0: q-1})]:
        a = [0] * degree + [1]
        expected = [0] * n
        for i, value in terms.items():
            expected[i] = value
        check(poly_reduce(a, n, q) == expected, 'Reduction of monomial')
    for _ in range(repeats):
        a = random_poly(n, q)
        check(poly_reduce(a, n, q) == a, 'Reduced polynomial')


def test_ntt(n, q, repeats):
    for a in [[0]*n, [1]+[0]*(n-1)] + [random_poly(n, q) for _ in range(repeats)]:
        check(intt(ntt(a, n, q), n, q) == a, 'NTT round trip')


def test_mul(n, q, repeats):
    zero = [0]*n
    one = [1]+[0]*(n-1)
    a = random_poly(n, q)
    for mul in (poly_mul, poly_mul_ntt):
        check(mul(a, zero, n, q) == zero, 'Multiplication by zero')
        check(mul(a, one, n, q) == a, 'Multiplication by one')
    for _ in range(repeats):
        a, b = random_poly(n, q), random_poly(n, q)
        check(poly_mul(a, b, n, q) == poly_mul_ntt(a, b, n, q), 'Multiplication mismatch')


def test_inv(n, q, repeats):
    one = [1]+[0]*(n-1)
    count = 0
    for _ in range(10*repeats):
        a = random_poly(n, q)
        try:
            b = poly_inv(a, n, q)
        except ValueError:
            continue
        c = poly_inv_ntt(a, n, q)
        check(b == c, 'Inverse mismatch')
        check(poly_mul(a, b, n, q) == one, 'Incorrect ordinary inverse')
        check(poly_mul(a, c, n, q) == one, 'Incorrect NTT inverse')
        count += 1
        if count == repeats:
            return
    raise AssertionError('Not enough invertible samples')


def test_noninvertible(n, q, repeats):
    d = block_size(n)
    _, constants = ntt_layers(n, q)
    a = [0]*n
    a[0], a[d] = (-constants[0]) % q, 1
    for value in ([0]*n, a):
        for inv in (poly_inv, poly_inv_ntt):
            try:
                inv(value, n, q)
            except ValueError:
                continue
            raise AssertionError('Non-invertible polynomial accepted')


def main():
    random.seed(42)
    repeats = 10
    tests = [test_add_sub, test_reduce, test_ntt, test_mul, test_inv, test_noninvertible]
    passed = 0
    for name, params in PARAMS.items():
        print('\n' + name)
        for test in tests:
            try:
                test(params['n'], params['q'], repeats)
            except Exception as error:
                print(f'{test.__name__:25} FAIL: {error}')
            else:
                print(f'{test.__name__:25} PASS')
                passed += 1
    total = len(PARAMS)*len(tests)
    print(f'\nTests passed: {passed}/{total}')
    if passed != total:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
