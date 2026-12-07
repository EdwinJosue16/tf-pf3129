# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

"""Toy RSA: each byte is encrypted separately, so it is not secure."""

from __future__ import annotations

import math
from dataclasses import dataclass

PUBLIC_EXPONENTS = (3, 5, 7, 11, 13, 17, 65537)


@dataclass(frozen=True)
class PublicKey:
    n: int
    e: int


@dataclass(frozen=True)
class PrivateKey:
    n: int
    d: int


def generate_keys(p: int, q: int) -> tuple[PublicKey, PrivateKey]:
    phi = (p - 1) * (q - 1)
    e = next(e for e in PUBLIC_EXPONENTS if e < phi and math.gcd(e, phi) == 1)
    public = PublicKey(p * q, e)
    return public, derive_private_key(public, p, q)


def derive_private_key(public: PublicKey, p: int, q: int) -> PrivateKey:
    """Whoever knows the factors of N can compute the private key."""
    return PrivateKey(public.n, pow(public.e, -1, (p - 1) * (q - 1)))


def encrypt(data: bytes, key: PublicKey) -> list[int]:
    return [pow(byte, key.e, key.n) for byte in data]


def decrypt(blocks: list[int], key: PrivateKey) -> bytes:
    return bytes(pow(block, key.d, key.n) for block in blocks)
