# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

"""Command-line options and their help."""

from __future__ import annotations

import argparse

DESCRIPTION = """\
Quantum cryptography in three acts: RSA protects a message, Shor's algorithm
breaks it and BB84 defends it."""

DETAILS = """\
about --step:
  Purpose: read each act calmly, present the program or take screenshots.
  Limits:
    - It needs a terminal where you can press Enter.
    - It pauses after each act, not inside it.
    - It does not change the results.

about --seed:
  Purpose: repeat a run, to compare results or find errors. Without it, every
  run is different.
  Limits:
    - N must be an integer, 0 or greater.
    - The times in act 1, and the years estimated from them, always change.
    - Results may change with other versions of Python or NumPy.
    - It only sets the random values; the message, the RSA keys and the number
      of photons are always the same.
    - If Shor's algorithm fails with a seed, it will always fail with it; use
      another one.

examples:
  python src/main.py                    run the three acts
  python src/main.py --step             pause after each act
  python src/main.py --seed 42          repeatable run
  python src/main.py --step --seed 42   both"""


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=DESCRIPTION,
        epilog=DETAILS,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--step", action="store_true", help="pause after each act until you press Enter"
    )
    parser.add_argument(
        "--seed", type=_seed, metavar="N", help="use the same random numbers in every run"
    )
    return parser.parse_args(argv)


def _seed(text: str) -> int:
    if not text.isdecimal():
        raise argparse.ArgumentTypeError(f"N must be an integer, 0 or greater (got {text!r})")
    return int(text)
