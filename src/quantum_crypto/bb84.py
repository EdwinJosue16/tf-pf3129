# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

"""BB84 quantum key distribution.

Error correction and privacy amplification are left out, and the classical
channel is assumed to be authenticated.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum
from typing import Protocol

SAMPLE_DIVISOR = 4


class Basis(Enum):
    RECTILINEAR = "+"
    DIAGONAL = "x"


BASES = (Basis.RECTILINEAR, Basis.DIAGONAL)


class Photon:
    """A polarized photon that can be measured only once."""

    def __init__(self, bit: int, basis: Basis) -> None:
        self._bit = bit
        self._basis = basis
        self._absorbed = False

    def measure(self, basis: Basis, rng: random.Random) -> int:
        if self._absorbed:
            raise RuntimeError("photon already absorbed")
        self._absorbed = True
        return self._bit if basis is self._basis else rng.randint(0, 1)


class Channel(Protocol):
    """Anything that carries photons from Alice to Bob."""

    def __call__(self, photons: list[Photon], rng: random.Random) -> list[Photon]: ...


def clean_channel(photons: list[Photon], rng: random.Random) -> list[Photon]:
    return photons


def tapped_channel(photons: list[Photon], rng: random.Random) -> list[Photon]:
    """Eve measures each photon in a random basis and resends what she saw."""
    resent = []
    for photon in photons:
        basis = rng.choice(BASES)
        resent.append(Photon(photon.measure(basis, rng), basis))
    return resent


@dataclass(frozen=True)
class KeyExchange:
    sifted_bits: int
    sample_size: int
    errors: int
    alice_key: list[int]
    bob_key: list[int]

    @property
    def error_rate(self) -> float:
        return self.errors / self.sample_size

    def is_secure(self, threshold: float) -> bool:
        return self.error_rate <= threshold


def exchange_key(photon_count: int, channel: Channel, rng: random.Random) -> KeyExchange:
    alice_bits = [rng.randint(0, 1) for _ in range(photon_count)]
    alice_bases = [rng.choice(BASES) for _ in range(photon_count)]
    sent = [Photon(bit, basis) for bit, basis in zip(alice_bits, alice_bases)]

    received = channel(sent, rng)

    bob_bases = [rng.choice(BASES) for _ in range(photon_count)]
    bob_bits = [photon.measure(basis, rng) for photon, basis in zip(received, bob_bases)]

    sifted = [
        (alice_bits[i], bob_bits[i])
        for i in range(photon_count)
        if alice_bases[i] is bob_bases[i]
    ]
    return _check_sample(sifted, rng)


def _check_sample(sifted: list[tuple[int, int]], rng: random.Random) -> KeyExchange:
    """Reveal part of the bits to count errors; the rest becomes the key."""
    sample_size = len(sifted) // SAMPLE_DIVISOR
    if sample_size == 0:
        raise ValueError("not enough photons to check the key")
    sample = set(rng.sample(range(len(sifted)), sample_size))
    kept = [pair for i, pair in enumerate(sifted) if i not in sample]
    return KeyExchange(
        sifted_bits=len(sifted),
        sample_size=sample_size,
        errors=sum(sifted[i][0] != sifted[i][1] for i in sample),
        alice_key=[alice for alice, _ in kept],
        bob_key=[bob for _, bob in kept],
    )
