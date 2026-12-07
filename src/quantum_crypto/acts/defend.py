# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

"""Act 3: how quantum mechanics protects the key."""

from __future__ import annotations

import random

from quantum_crypto import bb84, config
from quantum_crypto.console import Console
from quantum_crypto.symmetric import bits_to_bytes, keystream_encrypt

EVE_NOTE = "Eve measures every photon in a guessed basis and resends what she saw"


def run(console: Console, rng: random.Random) -> None:
    console.banner("ACT 3  HOW QUANTUM SOLVES IT  (BB84 quantum key distribution)")
    console.line("    Physics rules used: measuring a photon in the wrong basis gives a random")
    console.line("    result and destroys the original state; unknown photons can't be copied.")

    console.step("Attempt 1: Eve taps the fiber and intercepts every photon")
    _exchange(console, bb84.tapped_channel, rng, EVE_NOTE)

    console.step("Attempt 2: Alice and Bob switch to a clean fiber and retry")
    exchange = _exchange(console, bb84.clean_channel, rng)
    alice_key, bob_key = _session_key(exchange.alice_key), _session_key(exchange.bob_key)
    console.line(f"    session key (first 128 bits): {alice_key.hex()}")

    console.step("Bob encrypts with the quantum-distributed key; Alice decrypts")
    ciphertext = keystream_encrypt(config.MESSAGE.encode(), bob_key)
    message = keystream_encrypt(ciphertext, alice_key).decode()
    console.line(f'    "{config.MESSAGE}" -> {ciphertext.hex()}')
    console.line(f'    Alice reads: "{message}"')

    _show_conclusion(console)


def _session_key(bits: list[int]) -> bytes:
    return bits_to_bytes(bits[:config.SESSION_KEY_BYTES * 8])


def _exchange(
    console: Console, channel: bb84.Channel, rng: random.Random, channel_note: str | None = None
) -> bb84.KeyExchange:
    exchange = bb84.exchange_key(config.BB84_PHOTONS, channel, rng)
    console.line(f"    Alice sends {config.BB84_PHOTONS} photons, "
                 "each with a random bit in a random basis (+ or x)")
    if channel_note:
        console.line(f"    {channel_note}")
    console.line("    Bob measures each photon in his own random basis")
    console.line("    Public channel: they compare BASES only, "
                 f"keep matches -> {exchange.sifted_bits} bits")
    console.line(f"    They reveal {exchange.sample_size} of those bits to check: "
                 f"{exchange.errors} differ -> error rate {exchange.error_rate:.1%}")
    if exchange.is_secure(config.QBER_THRESHOLD):
        console.line(f"    Error rate is clean. Alice and Bob share {len(exchange.alice_key)} "
                     "secret bits (identical, never sent as bits)")
    else:
        console.line(f"    !! Error rate above {config.QBER_THRESHOLD:.0%}: "
                     "the photons were disturbed. Someone is listening. Key thrown away.")
    return exchange


def _show_conclusion(console: Console) -> None:
    console.step("Can Eve use Shor this time?")
    console.line("    No. No public key, no N, no math problem ever went over the wire.")
    console.line("    The key came from random photon measurements; the only way to learn it")
    console.line("    was to measure the photons, and that is exactly what gets detected.")

    console.line("\n    => Security now rests on physics, not on a problem being hard to compute.")
    console.line("       (In practice QKD needs dedicated fiber or satellite links, so most")
    console.line("        systems are also moving to post-quantum algorithms such as ML-KEM,")
    console.line("        classical math problems believed to resist quantum computers.)")
