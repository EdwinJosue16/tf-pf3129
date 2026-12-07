# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

import contextlib
import io
import unittest

from quantum_crypto import cli


class OptionsTest(unittest.TestCase):
    def test_default_options(self):
        args = cli.parse_args([])
        self.assertIsNone(args.seed)
        self.assertFalse(args.step)

    def test_all_options(self):
        args = cli.parse_args(["--seed", "42", "--step"])
        self.assertEqual(args.seed, 42)
        self.assertTrue(args.step)

    def test_zero_is_a_valid_seed(self):
        self.assertEqual(cli.parse_args(["--seed", "0"]).seed, 0)

    def test_invalid_seeds_are_rejected_with_a_clear_message(self):
        for seed in ("-1", "abc", "1.5", ""):
            with self.subTest(seed=seed):
                error = io.StringIO()
                with contextlib.redirect_stderr(error), self.assertRaises(SystemExit) as caught:
                    cli.parse_args([f"--seed={seed}"])
                self.assertEqual(caught.exception.code, 2)
                self.assertIn("N must be an integer, 0 or greater", error.getvalue())


class HelpTest(unittest.TestCase):
    def test_explains_both_options(self):
        for flag in ("--help", "-h"):
            with self.subTest(flag=flag):
                output = io.StringIO()
                with contextlib.redirect_stdout(output), self.assertRaises(SystemExit) as caught:
                    cli.parse_args([flag])
                self.assertEqual(caught.exception.code, 0)
                for option in ("--step", "--seed"):
                    section = output.getvalue().split(f"about {option}:")[1]
                    self.assertIn("Purpose:", section)
                    self.assertIn("Limits:", section)
