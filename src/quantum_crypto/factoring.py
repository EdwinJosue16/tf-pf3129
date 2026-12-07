# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

"""Prime numbers and classical factoring."""

from __future__ import annotations

import math
import random
import time
from typing import Callable

SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
SECONDS_PER_YEAR = 3600 * 24 * 365


def is_prime(n: int) -> bool:
    """Miller-Rabin test; exact for n < 3.3e24 with these bases."""
    if n < 2:
        return False
    for p in SMALL_PRIMES:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d, s = d // 2, s + 1
    return all(_passes_miller_rabin(n, base, d, s) for base in SMALL_PRIMES)


def _passes_miller_rabin(n: int, base: int, d: int, s: int) -> bool:
    x = pow(base, d, n)
    if x in (1, n - 1):
        return True
    for _ in range(s - 1):
        x = pow(x, 2, n)
        if x == n - 1:
            return True
    return False


def random_prime(bits: int, rng: random.Random) -> int:
    while True:
        candidate = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
        if is_prime(candidate):
            return candidate


def trial_division(n: int) -> int:
    """Return the smallest prime factor of n."""
    if n % 2 == 0:
        return 2
    factor = 3
    while factor * factor <= n:
        if n % factor == 0:
            return factor
        factor += 2
    return n


def time_trial_division(n: int, clock: Callable[[], float] = time.perf_counter) -> float:
    start = clock()
    trial_division(n)
    return clock() - start


def extrapolate_years_exponent(seconds: float, bits: int, target_bits: int) -> float:
    """Base-10 exponent of the years needed to factor a target_bits number.

    Trial division takes about sqrt(N) steps, so each extra bit of N
    multiplies the time by sqrt(2).
    """
    growth = (target_bits - bits) / 2 * math.log10(2)
    return math.log10(seconds) + growth - math.log10(SECONDS_PER_YEAR)
