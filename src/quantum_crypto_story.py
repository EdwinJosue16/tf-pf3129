"""
Quantum cryptography in three acts — simulation
============================================================
  ACT 1  How encryption works today
         RSA (public-key) exchanges a secret session key, the session key
         encrypts the message. A classical attacker would have to factor N,
         which takes impossibly long for real key sizes.

  ACT 2  How a quantum computer breaks it
         Shor's algorithm factors N fast, so the attacker rebuilds the RSA
         private key, unwraps the session key and reads everything,
         including traffic recorded years earlier ("harvest now, decrypt later").

  ACT 3  How quantum solves it
         BB84 quantum key distribution exchanges the session key with single
         photons. There is no math problem for Shor to attack, and any
         eavesdropper disturbs the photons and gets caught.

Simplifications (it's a teaching model, not production crypto):
  * Toy RSA with tiny primes (N = 391) so a quantum computer can be simulated.
  * Shor's quantum register is a numpy state vector; f(x) = a^x mod N is
    computed directly instead of being built gate by gate.
  * A SHA-256 keystream stands in for AES.
  * BB84 skips error correction / privacy amplification and assumes an
    authenticated classical channel.

Run:  python quantum_crypto_story.py
      python quantum_crypto_story.py --step      # pause between acts (for demos)
      python quantum_crypto_story.py --seed 42   # repeatable run
Needs: numpy
"""

from __future__ import annotations

import argparse
import hashlib
import math
import random
import time
from enum import Enum
from fractions import Fraction

import numpy as np

MESSAGE = "Meet at the hackathon, 9am"
P, Q_PRIME = 17, 23          # Alice's secret RSA primes (toy size)
SESSION_KEY_BYTES = 16       # 128-bit session key, like AES-128
BB84_PHOTONS = 2000
QBER_THRESHOLD = 0.11


# ======================================================================
# Shared helpers
# ======================================================================

def banner(title: str) -> None:
    print("\n" + "=" * 74)
    print(title)
    print("=" * 74)


def step(text: str) -> None:
    print(f"\n> {text}")


def keystream_encrypt(data: bytes, key: bytes) -> bytes:
    """Symmetric cipher stand-in for AES: XOR with a SHA-256 counter keystream.
    Encrypt and decrypt are the same operation."""
    out = bytearray()
    counter = 0
    while len(out) < len(data):
        out.extend(hashlib.sha256(key + counter.to_bytes(8, "big")).digest())
        counter += 1
    return bytes(d ^ k for d, k in zip(data, out))


def bits_to_bytes(bits: list[int]) -> bytes:
    return bytes(int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits) - 7, 8))


# ======================================================================
# Classical RSA (toy) and classical factoring
# ======================================================================

def make_rsa_key(p: int, q: int) -> tuple[int, int, int]:
    n, phi = p * q, (p - 1) * (q - 1)
    e = next(e for e in (3, 5, 7, 11, 13, 17, 65537) if math.gcd(e, phi) == 1 and e < phi)
    return n, e, pow(e, -1, phi)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d, s = d // 2, s + 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):  # deterministic < 3.3e24
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def random_prime(bits: int, rng: random.Random) -> int:
    while True:
        c = rng.getrandbits(bits) | (1 << (bits - 1)) | 1
        if is_prime(c):
            return c


def trial_division(n: int) -> int:
    """The obvious classical attack: try every odd divisor up to sqrt(n)."""
    if n % 2 == 0:
        return 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            return f
        f += 2
    return n


# ======================================================================
# Shor's algorithm (simulated quantum period finding)
# ======================================================================

def quantum_period_finding(a: int, n: int, rng: np.random.Generator) -> tuple[int, int]:
    t = math.ceil(math.log2(n * n))              # qubits in the counting register
    q = 2 ** t
    x = np.arange(q)
    fx = np.array([pow(a, int(xi), n) for xi in x])  # superposition: |x>|a^x mod n>

    values, counts = np.unique(fx, return_counts=True)   # measure 2nd register
    measured = rng.choice(values, p=counts / counts.sum())
    state = np.where(fx == measured, 1.0, 0.0).astype(complex)   # collapse -> comb
    state /= np.linalg.norm(state)

    state = np.fft.ifft(state, norm="ortho")     # Quantum Fourier Transform
    probs = np.abs(state) ** 2
    y = int(rng.choice(q, p=probs / probs.sum()))  # measure 1st register
    print(f"    {t}-qubit register ({q:,} amplitudes) -> superposition, collapse, QFT, "
          f"measured y = {y}")
    return y, q


def shor_factor(n: int, rng: np.random.Generator) -> tuple[int, int]:
    for attempt in range(1, 21):
        # Real Shor accepts a lucky a that already shares a factor with N; for N
        # this small that happens often, so the demo skips those to always show
        # the quantum step.
        a = int(rng.integers(2, n - 1))
        while math.gcd(a, n) > 1:
            a = int(rng.integers(2, n - 1))
        print(f"  attempt {attempt}: find the period of f(x) = {a}^x mod {n}")
        y, q = quantum_period_finding(a, n, rng)
        if y == 0:
            print("    measured 0, no information; retry")
            continue
        r = Fraction(y, q).limit_denominator(n).denominator
        r = next((r * m for m in range(1, 5) if pow(a, r * m, n) == 1), None)
        if r is None:
            print("    period not recovered from this measurement; retry")
            continue
        print(f"    continued fractions on {y}/{q} -> period r = {r}")
        if r % 2 or pow(a, r // 2, n) == n - 1:
            print("    unusable period (odd, or a^(r/2) = -1 mod N); retry")
            continue
        half = pow(a, r // 2, n)
        for f in (math.gcd(half - 1, n), math.gcd(half + 1, n)):
            if 1 < f < n:
                print(f"    gcd({a}^{r // 2} +/- 1, {n}) -> factor {f}")
                return f, n // f
    raise RuntimeError("Shor did not succeed; try another seed")


# ======================================================================
# BB84 quantum key distribution
# ======================================================================

class Basis(Enum):
    RECTILINEAR = "+"
    DIAGONAL = "x"


class Photon:
    """Private polarization state; measure() is the only access and it
    collapses / absorbs the photon, like the real thing."""

    def __init__(self, bit: int, basis: Basis) -> None:
        self._bit, self._basis, self._absorbed = bit, basis, False

    def measure(self, basis: Basis, rng: random.Random) -> int:
        if self._absorbed:
            raise RuntimeError("photon already absorbed")
        result = self._bit if basis == self._basis else rng.randint(0, 1)
        self._bit, self._basis, self._absorbed = result, basis, True
        return result


def bb84(n: int, eve: bool, rng: random.Random) -> list[int] | None:
    """Returns the shared key bits, or None if an eavesdropper was detected."""
    bases = (Basis.RECTILINEAR, Basis.DIAGONAL)
    a_bits = [rng.randint(0, 1) for _ in range(n)]
    a_bases = [rng.choice(bases) for _ in range(n)]
    photons = [Photon(b, B) for b, B in zip(a_bits, a_bases)]
    print(f"    Alice sends {n} photons, each with a random bit in a random basis (+ or x)")

    if eve:
        for i in range(n):  # intercept-resend: measure in a guessed basis, send a copy
            guess = rng.choice(bases)
            photons[i] = Photon(photons[i].measure(guess, rng), guess)
        print("    Eve measures every photon in a guessed basis and resends what she saw")

    b_bases = [rng.choice(bases) for _ in range(n)]
    b_bits = [p.measure(B, rng) for p, B in zip(photons, b_bases)]
    print("    Bob measures each photon in his own random basis")

    sifted = [(a, b) for a, b, x, y in zip(a_bits, b_bits, a_bases, b_bases) if x == y]
    print(f"    Public channel: they compare BASES only, keep matches -> {len(sifted)} bits")

    sample = set(rng.sample(range(len(sifted)), len(sifted) // 4))
    errors = sum(sifted[i][0] != sifted[i][1] for i in sample)
    qber = errors / len(sample)
    print(f"    They reveal {len(sample)} of those bits to check: {errors} differ "
          f"-> error rate {qber:.1%}")

    if qber > QBER_THRESHOLD:
        print(f"    !! Error rate above {QBER_THRESHOLD:.0%}: the photons were disturbed. "
              "Someone is listening. Key thrown away.")
        return None
    key = [a for i, (a, _) in enumerate(sifted) if i not in sample]
    bob_key = [b for i, (_, b) in enumerate(sifted) if i not in sample]
    assert key == bob_key
    print(f"    Error rate is clean. Alice and Bob share {len(key)} secret bits "
          "(identical, never sent as bits)")
    return key


# ======================================================================
# The three acts
# ======================================================================

def act1(rng: random.Random, pause) -> dict:
    banner("ACT 1  HOW ENCRYPTION WORKS TODAY  (RSA key exchange + symmetric cipher)")

    step("Alice creates an RSA key pair and publishes the public half")
    n, e, d = make_rsa_key(P, Q_PRIME)
    print(f"    public key  (anyone sees): N = {n}, e = {e}")
    print(f"    private key (Alice only) : d = {d}, because she knows N = {P} x {Q_PRIME}")

    step("Bob makes a random 128-bit session key and wraps it with Alice's public key")
    session_key = bytes(rng.getrandbits(8) for _ in range(SESSION_KEY_BYTES))
    wrapped = [pow(b, e, n) for b in session_key]   # toy: one RSA block per byte
    print(f"    session key : {session_key.hex()}")
    print(f"    wrapped key : {wrapped[:8]} ...  (sent over the internet)")

    step("Bob encrypts the message with the session key (fast symmetric cipher, like AES)")
    cipher = keystream_encrypt(MESSAGE.encode(), session_key)
    print(f'    "{MESSAGE}" -> {cipher.hex()}')

    step("Alice unwraps the session key with her private key and decrypts")
    unwrapped = bytes(pow(c, d, n) for c in wrapped)
    print(f'    session key recovered: {unwrapped == session_key}, message: '
          f'"{keystream_encrypt(cipher, unwrapped).decode()}"')

    step("Eve recorded everything. To read it she must factor N. How hard is that classically?")
    print("    Timing trial division on growing RSA moduli (real runs on this machine):")
    timings = []
    for bits in (12, 14, 16, 18, 20, 22):
        n_test = random_prime(bits, rng) * random_prime(bits, rng)
        t0 = time.perf_counter()
        trial_division(n_test)
        dt = time.perf_counter() - t0
        timings.append((2 * bits, dt))
        print(f"      {2 * bits:>3}-bit N: {dt:9.4f} s")
    # Trial division cost ~ sqrt(N): each extra bit of N multiplies time by sqrt(2).
    nbits, dt = timings[-1]
    years = dt * 2 ** ((2048 - nbits) / 2) / (3600 * 24 * 365)
    print(f"    Extrapolated to a real 2048-bit key: ~10^{math.log10(years):.0f} years "
          "with trial division.")
    print("    (The best classical method, the number field sieve, is far faster than this,")
    print("     but 2048-bit RSA is still considered out of reach for classical computers.)")
    print("\n    => Today's security rests on one assumption: factoring is too hard.")
    pause()
    return {"n": n, "e": e, "wrapped": wrapped, "cipher": cipher, "session_key": session_key}


def act2(recorded: dict, np_rng: np.random.Generator, pause) -> None:
    banner("ACT 2  HOW A QUANTUM COMPUTER BREAKS IT  (Shor's algorithm)")
    n, e = recorded["n"], recorded["e"]

    step(f"Eve has only the public key (N = {n}, e = {e}) and the recorded traffic")
    step("She runs Shor's algorithm: factoring becomes finding the period of a^x mod N")
    p, q = shor_factor(n, np_rng)
    print(f"    => N = {n} = {p} x {q}")

    step("With the factors she rebuilds Alice's private key")
    d = pow(e, -1, (p - 1) * (q - 1))
    print(f"    d = e^-1 mod (p-1)(q-1) = {d}")

    step("She unwraps the recorded session key and decrypts the recorded message")
    key = bytes(pow(c, d, n) for c in recorded["wrapped"])
    print(f"    session key: {key.hex()}  (correct: {key == recorded['session_key']})")
    print(f'    message    : "{keystream_encrypt(recorded["cipher"], key).decode()}"')

    print("\n    => Shor's runtime grows only polynomially with key size. With a large enough")
    print("       quantum computer, 2048-bit RSA falls the same way. Traffic recorded today")
    print("       can be decrypted later: 'harvest now, decrypt later'.")
    pause()


def act3(rng: random.Random, pause) -> None:
    banner("ACT 3  HOW QUANTUM SOLVES IT  (BB84 quantum key distribution)")
    print("    Physics rules used: measuring a photon in the wrong basis gives a random")
    print("    result and destroys the original state; unknown photons can't be copied.")

    step("Attempt 1: Eve taps the fiber and intercepts every photon")
    key = bb84(BB84_PHOTONS, eve=True, rng=rng)
    assert key is None

    step("Attempt 2: Alice and Bob switch to a clean fiber and retry")
    key_bits = None
    while key_bits is None:
        key_bits = bb84(BB84_PHOTONS, eve=False, rng=rng)
    session_key = bits_to_bytes(key_bits[:SESSION_KEY_BYTES * 8])
    print(f"    session key (first 128 bits): {session_key.hex()}")

    step("Bob encrypts with the quantum-distributed key; Alice decrypts")
    cipher = keystream_encrypt(MESSAGE.encode(), session_key)
    print(f'    "{MESSAGE}" -> {cipher.hex()}')
    print(f'    Alice reads: "{keystream_encrypt(cipher, session_key).decode()}"')

    step("Can Eve use Shor this time?")
    print("    No. No public key, no N, no math problem ever went over the wire.")
    print("    The key came from random photon measurements; the only way to learn it")
    print("    was to measure the photons, and that is exactly what gets detected.")

    print("\n    => Security now rests on physics, not on a problem being hard to compute.")
    print("       (In practice QKD needs dedicated fiber or satellite links, so most")
    print("        systems are also moving to post-quantum algorithms such as ML-KEM,")
    print("        classical math problems believed to resist quantum computers.)")
    pause()


def main() -> None:
    parser = argparse.ArgumentParser(description="Quantum cryptography in three acts")
    parser.add_argument("--seed", type=int, default=None, help="random seed for a repeatable run")
    parser.add_argument("--step", action="store_true", help="pause for Enter between acts")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    np_rng = np.random.default_rng(args.seed)
    pause = (lambda: input("\n[Enter for the next act] ")) if args.step else (lambda: None)

    recorded = act1(rng, pause)
    act2(recorded, np_rng, pause)
    act3(rng, pause)
    banner("SUMMARY")
    print("  1. Today   : RSA protects the session key because factoring is classically hard.")
    print("  2. Quantum : Shor factors fast, so recorded RSA traffic can be decrypted.")
    print("  3. Answer  : BB84 shares keys with photons; eavesdropping shows up as errors.")


if __name__ == "__main__":
    main()
