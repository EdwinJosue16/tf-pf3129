# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

import unittest

from quantum_crypto import rsa


class RsaTest(unittest.TestCase):
    def setUp(self):
        self.public, self.private = rsa.generate_keys(17, 23)

    def test_generates_the_expected_keys(self):
        self.assertEqual(self.public, rsa.PublicKey(n=391, e=3))
        self.assertEqual(self.private, rsa.PrivateKey(n=391, d=235))

    def test_skips_exponents_that_share_a_factor_with_phi(self):
        public, _ = rsa.generate_keys(7, 31)
        self.assertEqual(public.e, 7)

    def test_every_byte_survives_encryption(self):
        data = bytes(range(256))
        self.assertEqual(rsa.decrypt(rsa.encrypt(data, self.public), self.private), data)

    def test_encryption_hides_the_data(self):
        self.assertNotEqual(rsa.encrypt(b"key", self.public), list(b"key"))

    def test_the_factors_reveal_the_private_key_in_any_order(self):
        self.assertEqual(rsa.derive_private_key(self.public, 17, 23), self.private)
        self.assertEqual(rsa.derive_private_key(self.public, 23, 17), self.private)
