# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

"""Entry point: runs the three acts in order."""

from __future__ import annotations

import random
import sys

import numpy as np

from quantum_crypto import cli
from quantum_crypto.acts import attack, defend, protect
from quantum_crypto.console import Console
from quantum_crypto.shor import ShorError


def run_story(console: Console, rng: random.Random, quantum_rng: np.random.Generator) -> None:
    protected = protect.run(console, rng)
    console.pause()

    attack.run(console, protected.traffic, protected.session_key, quantum_rng)
    console.pause()

    defend.run(console, rng)
    console.pause()

    show_summary(console)


def show_summary(console: Console) -> None:
    console.banner("SUMMARY")
    console.line("  1. Today   : RSA protects the session key because factoring is classically hard.")
    console.line("  2. Quantum : Shor factors fast, so recorded RSA traffic can be decrypted.")
    console.line("  3. Answer  : BB84 shares keys with photons; eavesdropping shows up as errors.")


def main(argv: list[str] | None = None) -> None:
    args = cli.parse_args(argv)
    console = Console(interactive=args.step)
    try:
        run_story(console, random.Random(args.seed), np.random.default_rng(args.seed))
    except ShorError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
