# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

import random
import unittest

from quantum_crypto import bb84
from quantum_crypto.bb84 import Basis, KeyExchange, Photon

PHOTONS = 2000
THRESHOLD = 0.11


class PhotonTest(unittest.TestCase):
    def setUp(self):
        self.rng = random.Random(1)

    def test_same_basis_gives_the_original_bit(self):
        for basis in Basis:
            for bit in (0, 1) * 20:
                self.assertEqual(Photon(bit, basis).measure(basis, self.rng), bit)

    def test_wrong_basis_gives_a_random_bit(self):
        ones = sum(
            Photon(0, Basis.RECTILINEAR).measure(Basis.DIAGONAL, self.rng) for _ in range(2000)
        )
        self.assertAlmostEqual(ones / 2000, 0.5, delta=0.05)

    def test_can_be_measured_only_once(self):
        photon = Photon(1, Basis.DIAGONAL)
        photon.measure(Basis.DIAGONAL, self.rng)
        with self.assertRaises(RuntimeError):
            photon.measure(Basis.DIAGONAL, self.rng)


class KeyExchangeTest(unittest.TestCase):
    def test_clean_channel_gives_both_the_same_key(self):
        for seed in range(10):
            exchange = bb84.exchange_key(PHOTONS, bb84.clean_channel, random.Random(seed))
            self.assertEqual(exchange.errors, 0)
            self.assertEqual(exchange.alice_key, exchange.bob_key)
            self.assertTrue(exchange.is_secure(THRESHOLD))

    def test_eavesdropper_causes_about_a_quarter_of_errors(self):
        rates = []
        for seed in range(20):
            exchange = bb84.exchange_key(PHOTONS, bb84.tapped_channel, random.Random(seed))
            self.assertFalse(exchange.is_secure(THRESHOLD))
            rates.append(exchange.error_rate)
        self.assertAlmostEqual(sum(rates) / len(rates), 0.25, delta=0.02)

    def test_bases_match_about_half_of_the_time(self):
        exchange = bb84.exchange_key(PHOTONS, bb84.clean_channel, random.Random(1))
        self.assertAlmostEqual(exchange.sifted_bits / PHOTONS, 0.5, delta=0.05)

    def test_revealed_bits_are_not_part_of_the_key(self):
        exchange = bb84.exchange_key(PHOTONS, bb84.clean_channel, random.Random(1))
        self.assertEqual(exchange.sample_size, exchange.sifted_bits // 4)
        self.assertEqual(len(exchange.alice_key), exchange.sifted_bits - exchange.sample_size)

    def test_key_is_long_enough_and_random(self):
        exchange = bb84.exchange_key(PHOTONS, bb84.clean_channel, random.Random(1))
        self.assertGreaterEqual(len(exchange.alice_key), 128)
        self.assertAlmostEqual(sum(exchange.alice_key) / len(exchange.alice_key), 0.5, delta=0.1)

    def test_accepts_any_channel(self):
        def noisy_channel(photons, rng):
            """Eve taps only one photon out of ten."""
            return [
                bb84.tapped_channel([photon], rng)[0] if i % 10 == 0 else photon
                for i, photon in enumerate(photons)
            ]

        exchange = bb84.exchange_key(PHOTONS, noisy_channel, random.Random(1))
        self.assertGreater(exchange.errors, 0)
        self.assertTrue(exchange.is_secure(THRESHOLD))

    def test_too_few_photons(self):
        with self.assertRaises(ValueError):
            bb84.exchange_key(1, bb84.clean_channel, random.Random(1))

    def test_threshold_itself_is_still_secure(self):
        at_limit = KeyExchange(400, 100, 11, [], [])
        above_limit = KeyExchange(400, 100, 12, [], [])
        self.assertTrue(at_limit.is_secure(THRESHOLD))
        self.assertFalse(above_limit.is_secure(THRESHOLD))
