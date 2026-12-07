# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

"""Act 1: how encryption works today."""

from __future__ import annotations

import random
from dataclasses import dataclass

from quantum_crypto import config, factoring, rsa
from quantum_crypto.console import Console
from quantum_crypto.symmetric import keystream_encrypt


@dataclass(frozen=True)
class Traffic:
    """What anyone listening to the public channel can record."""

    public_key: rsa.PublicKey
    wrapped_key: list[int]
    ciphertext: bytes


@dataclass(frozen=True)
class ProtectResult:
    traffic: Traffic
    session_key: bytes


def run(console: Console, rng: random.Random) -> ProtectResult:
    console.banner("ACT 1  HOW ENCRYPTION WORKS TODAY  (RSA key exchange + symmetric cipher)")
    public, private = _create_keys(console)
    result = _send_message(console, public, rng)
    _read_message(console, private, result)
    _show_classical_attack(console, rng)
    console.line("\n    => Today's security rests on one assumption: factoring is too hard.")
    return result


def _create_keys(console: Console) -> tuple[rsa.PublicKey, rsa.PrivateKey]:
    p, q = config.RSA_PRIMES
    public, private = rsa.generate_keys(p, q)
    console.step("Alice creates an RSA key pair and publishes the public half")
    console.line(f"    public key  (anyone sees): N = {public.n}, e = {public.e}")
    console.line(f"    private key (Alice only) : d = {private.d}, "
                 f"because she knows N = {p} x {q}")
    return public, private


def _send_message(console: Console, public: rsa.PublicKey, rng: random.Random) -> ProtectResult:
    console.step("Bob makes a random 128-bit session key and wraps it with Alice's public key")
    session_key = bytes(rng.getrandbits(8) for _ in range(config.SESSION_KEY_BYTES))
    wrapped_key = rsa.encrypt(session_key, public)
    console.line(f"    session key : {session_key.hex()}")
    console.line(f"    wrapped key : {wrapped_key[:8]} ...  (sent over the internet)")

    console.step("Bob encrypts the message with the session key "
                 "(fast symmetric cipher, like AES)")
    ciphertext = keystream_encrypt(config.MESSAGE.encode(), session_key)
    console.line(f'    "{config.MESSAGE}" -> {ciphertext.hex()}')
    return ProtectResult(Traffic(public, wrapped_key, ciphertext), session_key)


def _read_message(console: Console, private: rsa.PrivateKey, result: ProtectResult) -> None:
    console.step("Alice unwraps the session key with her private key and decrypts")
    unwrapped = rsa.decrypt(result.traffic.wrapped_key, private)
    message = keystream_encrypt(result.traffic.ciphertext, unwrapped).decode()
    console.line(f"    session key recovered: {unwrapped == result.session_key}, "
                 f'message: "{message}"')


def _show_classical_attack(console: Console, rng: random.Random) -> None:
    console.step("Eve recorded everything. To read it she must factor N. "
                 "How hard is that classically?")
    console.line("    Timing trial division on growing RSA moduli (real runs on this machine):")
    bits, seconds = 0, 0.0
    for prime_bits in config.BENCHMARK_PRIME_BITS:
        n = factoring.random_prime(prime_bits, rng) * factoring.random_prime(prime_bits, rng)
        bits, seconds = 2 * prime_bits, factoring.time_trial_division(n)
        console.line(f"      {bits:>3}-bit N: {seconds:9.4f} s")

    exponent = factoring.extrapolate_years_exponent(seconds, bits, config.REAL_RSA_BITS)
    console.line(f"    Extrapolated to a real {config.REAL_RSA_BITS}-bit key: "
                 f"~10^{exponent:.0f} years with trial division.")
    console.line("    (The best classical method, the number field sieve, is far faster than this,")
    console.line("     but 2048-bit RSA is still considered out of reach for classical computers.)")
