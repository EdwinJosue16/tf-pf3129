# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

import unittest

from quantum_crypto.symmetric import bits_to_bytes, keystream_encrypt


class KeystreamTest(unittest.TestCase):
    def test_decrypting_returns_the_original_message(self):
        for message in (b"", b"short", b"longer than one SHA-256 block " * 5):
            with self.subTest(length=len(message)):
                encrypted = keystream_encrypt(message, b"key")
                self.assertEqual(keystream_encrypt(encrypted, b"key"), message)

    def test_known_ciphertext_does_not_change(self):
        key = bytes.fromhex("a31c06bd463e3923bc1aadbde48b1697")
        expected = "43095ea596aa874087a82788b230cd2759e20d71b8f9e6e3f4fe"
        self.assertEqual(keystream_encrypt(b"Meet at the hackathon, 9am", key).hex(), expected)

    def test_wrong_key_does_not_decrypt(self):
        encrypted = keystream_encrypt(b"secret", b"key")
        self.assertNotEqual(keystream_encrypt(encrypted, b"other"), b"secret")

    def test_keystream_does_not_repeat_between_blocks(self):
        stream = keystream_encrypt(bytes(64), b"key")
        self.assertNotEqual(stream[:32], stream[32:])


class BitsToBytesTest(unittest.TestCase):
    def test_packs_the_most_significant_bit_first(self):
        self.assertEqual(bits_to_bytes([1, 0, 0, 0, 0, 0, 0, 1]), b"\x81")

    def test_drops_an_incomplete_byte(self):
        self.assertEqual(bits_to_bytes([1] * 15), b"\xff")
        self.assertEqual(bits_to_bytes([1] * 7), b"")
