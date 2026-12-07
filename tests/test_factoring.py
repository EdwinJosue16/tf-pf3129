# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

import math
import random
import unittest

from quantum_crypto import factoring


class IsPrimeTest(unittest.TestCase):
    def test_agrees_with_the_definition(self):
        for n in range(-2, 3000):
            expected = n > 1 and all(n % d for d in range(2, math.isqrt(max(n, 0)) + 1))
            self.assertEqual(factoring.is_prime(n), expected, n)

    def test_large_numbers(self):
        self.assertTrue(factoring.is_prime(2 ** 61 - 1))
        self.assertFalse(factoring.is_prime((2 ** 31 - 1) * (2 ** 19 - 1)))

    def test_rejects_a_strong_pseudoprime(self):
        # Passes Miller-Rabin for bases 2, 3, 5 and 7, but it is composite.
        self.assertFalse(factoring.is_prime(3215031751))


class RandomPrimeTest(unittest.TestCase):
    def test_has_the_requested_size(self):
        rng = random.Random(1)
        for bits in (8, 12, 22):
            prime = factoring.random_prime(bits, rng)
            self.assertTrue(factoring.is_prime(prime))
            self.assertEqual(prime.bit_length(), bits)


class TrialDivisionTest(unittest.TestCase):
    def test_returns_the_smallest_factor(self):
        for n, factor in ((391, 17), (10, 2), (49, 7), (97, 97)):
            with self.subTest(n=n):
                self.assertEqual(factoring.trial_division(n), factor)

    def test_time_comes_from_the_clock(self):
        ticks = iter([10.0, 12.5])
        self.assertEqual(factoring.time_trial_division(391, clock=lambda: next(ticks)), 2.5)


class ExtrapolationTest(unittest.TestCase):
    def test_one_year_without_extra_bits(self):
        exponent = factoring.extrapolate_years_exponent(factoring.SECONDS_PER_YEAR, 44, 44)
        self.assertAlmostEqual(exponent, 0)

    def test_two_extra_bits_double_the_time(self):
        exponent = factoring.extrapolate_years_exponent(factoring.SECONDS_PER_YEAR, 44, 46)
        self.assertAlmostEqual(10 ** exponent, 2)
