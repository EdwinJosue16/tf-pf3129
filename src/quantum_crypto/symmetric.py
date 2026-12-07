# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

"""Symmetric encryption with a shared session key."""

from __future__ import annotations

import hashlib


def keystream_encrypt(data: bytes, key: bytes) -> bytes:
    """XOR the data with a SHA-256 keystream, a stand-in for AES.

    Encrypting and decrypting are the same operation.
    """
    stream = bytearray()
    counter = 0
    while len(stream) < len(data):
        stream.extend(hashlib.sha256(key + counter.to_bytes(8, "big")).digest())
        counter += 1
    return bytes(d ^ k for d, k in zip(data, stream))


def bits_to_bytes(bits: list[int]) -> bytes:
    """Pack bits into bytes, dropping any incomplete final byte."""
    return bytes(
        int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits) - 7, 8)
    )
