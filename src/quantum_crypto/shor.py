# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

"""Shor's algorithm on a simulated quantum register."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum, auto
from fractions import Fraction
from typing import Iterator, Protocol

import numpy as np

MAX_ATTEMPTS = 20


class ShorError(RuntimeError):
    """No attempt found the factors."""


class Outcome(Enum):
    SUCCESS = auto()
    NO_INFORMATION = auto()
    PERIOD_NOT_FOUND = auto()
    UNUSABLE_PERIOD = auto()
    TRIVIAL_FACTORS = auto()


@dataclass(frozen=True)
class Measurement:
    value: int
    qubits: int

    @property
    def size(self) -> int:
        return 2 ** self.qubits


@dataclass(frozen=True)
class Attempt:
    base: int
    measurement: Measurement
    outcome: Outcome
    period: int | None = None
    factors: tuple[int, int] | None = None


class QuantumRegister(Protocol):
    """Anything that can run the quantum part of Shor's algorithm."""

    def __call__(self, a: int, n: int, rng: np.random.Generator) -> Measurement: ...


def simulated_register(a: int, n: int, rng: np.random.Generator) -> Measurement:
    qubits = math.ceil(math.log2(n * n))
    size = 2 ** qubits

    # Superposition: |x>|a^x mod n> for every x.
    fx = np.array([pow(a, x, n) for x in range(size)])

    # Measuring the second register leaves only the x values that share f(x).
    values, counts = np.unique(fx, return_counts=True)
    observed = rng.choice(values, p=counts / counts.sum())
    state = (fx == observed).astype(complex)
    state /= np.linalg.norm(state)

    # NumPy's inverse FFT has the sign convention of the QFT.
    state = np.fft.ifft(state, norm="ortho")
    probabilities = np.abs(state) ** 2
    value = int(rng.choice(size, p=probabilities / probabilities.sum()))
    return Measurement(value, qubits)


def recover_period(a: int, n: int, measurement: Measurement) -> int | None:
    """Continued fractions may give a divisor of the period, so try multiples."""
    r = Fraction(measurement.value, measurement.size).limit_denominator(n).denominator
    return next((r * m for m in range(1, 5) if pow(a, r * m, n) == 1), None)


def is_usable_period(a: int, n: int, period: int) -> bool:
    return period % 2 == 0 and pow(a, period // 2, n) != n - 1


def factors_from_period(a: int, n: int, period: int) -> tuple[int, int] | None:
    half = pow(a, period // 2, n)
    for factor in (math.gcd(half - 1, n), math.gcd(half + 1, n)):
        if 1 < factor < n:
            return factor, n // factor
    return None


def interpret_measurement(a: int, n: int, measurement: Measurement) -> Attempt:
    """Classical part of the algorithm: from a measurement to the factors."""
    if measurement.value == 0:
        return Attempt(a, measurement, Outcome.NO_INFORMATION)
    period = recover_period(a, n, measurement)
    if period is None:
        return Attempt(a, measurement, Outcome.PERIOD_NOT_FOUND)
    if not is_usable_period(a, n, period):
        return Attempt(a, measurement, Outcome.UNUSABLE_PERIOD, period)
    factors = factors_from_period(a, n, period)
    if factors is None:
        return Attempt(a, measurement, Outcome.TRIVIAL_FACTORS, period)
    return Attempt(a, measurement, Outcome.SUCCESS, period, factors)


def choose_base(n: int, rng: np.random.Generator) -> int:
    """Pick a base coprime with n, so the demo always needs the quantum step."""
    while True:
        a = int(rng.integers(2, n - 1))
        if math.gcd(a, n) == 1:
            return a


def run_shor(
    n: int,
    rng: np.random.Generator,
    register: QuantumRegister = simulated_register,
    max_attempts: int = MAX_ATTEMPTS,
) -> Iterator[Attempt]:
    """Yield every attempt; the last one holds the factors."""
    for _ in range(max_attempts):
        a = choose_base(n, rng)
        attempt = interpret_measurement(a, n, register(a, n, rng))
        yield attempt
        if attempt.outcome is Outcome.SUCCESS:
            return
    raise ShorError("Shor did not succeed; try another seed")
