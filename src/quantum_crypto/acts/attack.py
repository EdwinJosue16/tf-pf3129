# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

"""Act 2: how a quantum computer breaks RSA."""

from __future__ import annotations

import numpy as np

from quantum_crypto import rsa, shor
from quantum_crypto.acts.protect import Traffic
from quantum_crypto.console import Console
from quantum_crypto.symmetric import keystream_encrypt

RETRY_MESSAGES = {
    shor.Outcome.NO_INFORMATION: "measured 0, no information; retry",
    shor.Outcome.PERIOD_NOT_FOUND: "period not recovered from this measurement; retry",
    shor.Outcome.UNUSABLE_PERIOD: "unusable period (odd, or a^(r/2) = -1 mod N); retry",
    shor.Outcome.TRIVIAL_FACTORS: "only trivial factors found; retry",
}


def run(
    console: Console,
    traffic: Traffic,
    expected_key: bytes,
    rng: np.random.Generator,
    register: shor.QuantumRegister = shor.simulated_register,
) -> None:
    """Eve uses only the recorded traffic; expected_key just checks her result."""
    console.banner("ACT 2  HOW A QUANTUM COMPUTER BREAKS IT  (Shor's algorithm)")
    public = traffic.public_key

    console.step(f"Eve has only the public key (N = {public.n}, e = {public.e}) "
                 "and the recorded traffic")
    console.step("She runs Shor's algorithm: factoring becomes finding the period of a^x mod N")
    p, q = _factor(console, public.n, rng, register)
    console.line(f"    => N = {public.n} = {p} x {q}")

    console.step("With the factors she rebuilds Alice's private key")
    private = rsa.derive_private_key(public, p, q)
    console.line(f"    d = e^-1 mod (p-1)(q-1) = {private.d}")

    console.step("She unwraps the recorded session key and decrypts the recorded message")
    key = rsa.decrypt(traffic.wrapped_key, private)
    message = keystream_encrypt(traffic.ciphertext, key).decode()
    console.line(f"    session key: {key.hex()}  (correct: {key == expected_key})")
    console.line(f'    message    : "{message}"')

    console.line("\n    => Shor's runtime grows only polynomially with key size. With a large enough")
    console.line("       quantum computer, 2048-bit RSA falls the same way. Traffic recorded today")
    console.line("       can be decrypted later: 'harvest now, decrypt later'.")


def _factor(
    console: Console, n: int, rng: np.random.Generator, register: shor.QuantumRegister
) -> tuple[int, int]:
    for number, attempt in enumerate(shor.run_shor(n, rng, register), start=1):
        _show_attempt(console, number, n, attempt)
    return attempt.factors


def _show_attempt(console: Console, number: int, n: int, attempt: shor.Attempt) -> None:
    measurement = attempt.measurement
    console.line(f"  attempt {number}: find the period of f(x) = {attempt.base}^x mod {n}")
    console.line(f"    {measurement.qubits}-qubit register ({measurement.size:,} amplitudes) "
                 f"-> superposition, collapse, QFT, measured y = {measurement.value}")
    if attempt.period is not None:
        console.line(f"    continued fractions on {measurement.value}/{measurement.size} "
                     f"-> period r = {attempt.period}")
    if attempt.outcome is shor.Outcome.SUCCESS:
        console.line(f"    gcd({attempt.base}^{attempt.period // 2} +/- 1, {n}) "
                     f"-> factor {attempt.factors[0]}")
    else:
        console.line(f"    {RETRY_MESSAGES[attempt.outcome]}")
