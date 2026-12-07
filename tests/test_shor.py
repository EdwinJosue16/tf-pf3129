# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

import math
import unittest

import numpy as np

from quantum_crypto import shor
from quantum_crypto.shor import Measurement, Outcome

N = 391


def order(a, n):
    return next(r for r in range(1, n) if pow(a, r, n) == 1)


def ideal_register(a, n, rng):
    """Register that always measures the peak closest to size / period."""
    qubits = math.ceil(math.log2(n * n))
    return Measurement(round(2 ** qubits / order(a, n)), qubits)


def useless_register(a, n, rng):
    return Measurement(0, 18)


class SimulatedRegisterTest(unittest.TestCase):
    def test_only_measures_multiples_allowed_by_the_period(self):
        # 7^x mod 15 has period 4, so with 256 states the peaks are 256/4 apart.
        rng = np.random.default_rng(1)
        measured = {shor.simulated_register(7, 15, rng).value for _ in range(60)}
        self.assertEqual(measured, {0, 64, 128, 192})

    def test_uses_enough_qubits(self):
        measurement = shor.simulated_register(36, N, np.random.default_rng(1))
        self.assertEqual(measurement.qubits, 18)
        self.assertEqual(measurement.size, 262_144)
        self.assertGreaterEqual(measurement.size, N ** 2)


class InterpretMeasurementTest(unittest.TestCase):
    def test_success(self):
        attempt = shor.interpret_measurement(36, N, Measurement(223418, 18))
        self.assertIs(attempt.outcome, Outcome.SUCCESS)
        self.assertEqual(attempt.period, 88)
        self.assertEqual(set(attempt.factors), {17, 23})

    def test_zero_gives_no_information(self):
        attempt = shor.interpret_measurement(36, N, Measurement(0, 18))
        self.assertIs(attempt.outcome, Outcome.NO_INFORMATION)

    def test_period_not_found(self):
        attempt = shor.interpret_measurement(36, N, Measurement(1, 18))
        self.assertIs(attempt.outcome, Outcome.PERIOD_NOT_FOUND)

    def test_odd_period_is_unusable(self):
        a = pow(36, 8, N)
        self.assertEqual(order(a, N), 11)
        attempt = shor.interpret_measurement(a, N, ideal_register(a, N, None))
        self.assertIs(attempt.outcome, Outcome.UNUSABLE_PERIOD)

    def test_half_power_equal_to_minus_one_is_unusable(self):
        a = N - 1
        attempt = shor.interpret_measurement(a, N, ideal_register(a, N, None))
        self.assertIs(attempt.outcome, Outcome.UNUSABLE_PERIOD)

    def test_period_is_recovered_from_one_of_its_divisors(self):
        # A peak at size * 2/88 only reveals 44, half of the real period.
        measurement = Measurement(round(2 ** 18 * 2 / 88), 18)
        self.assertEqual(shor.recover_period(36, N, measurement), 88)

    def test_twice_the_period_only_gives_trivial_factors(self):
        self.assertIsNone(shor.factors_from_period(36, N, 2 * 88))


class RunShorTest(unittest.TestCase):
    def test_factors_with_the_simulated_register(self):
        for n, factors in ((15, {3, 5}), (21, {3, 7}), (N, {17, 23})):
            with self.subTest(n=n):
                *_, last = shor.run_shor(n, np.random.default_rng(1))
                self.assertEqual(set(last.factors), factors)

    def test_stops_at_the_first_success(self):
        for seed in range(10):
            *failed, last = shor.run_shor(N, np.random.default_rng(seed), ideal_register)
            self.assertIs(last.outcome, Outcome.SUCCESS)
            self.assertNotIn(Outcome.SUCCESS, [attempt.outcome for attempt in failed])

    def test_retries_after_a_failed_measurement(self):
        calls = []

        def fails_once(a, n, rng):
            calls.append(a)
            return useless_register(a, n, rng) if len(calls) == 1 else ideal_register(a, n, rng)

        attempts = list(shor.run_shor(N, np.random.default_rng(1), fails_once))
        self.assertIs(attempts[0].outcome, Outcome.NO_INFORMATION)
        self.assertIs(attempts[-1].outcome, Outcome.SUCCESS)

    def test_gives_up_after_the_maximum_number_of_attempts(self):
        attempts = []
        with self.assertRaises(shor.ShorError):
            for attempt in shor.run_shor(N, np.random.default_rng(1), useless_register, 5):
                attempts.append(attempt)
        self.assertEqual(len(attempts), 5)

    def test_bases_share_no_factor_with_n(self):
        rng = np.random.default_rng(1)
        for _ in range(300):
            self.assertEqual(math.gcd(shor.choose_base(N, rng), N), 1)
