# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

import contextlib
import io
import random
import re
import unittest
from unittest import mock

import numpy as np

import main
from quantum_crypto import config
from quantum_crypto.console import Console
from quantum_crypto.shor import ShorError


def run_story(seed, interactive=False):
    """Run the whole program and return its text and the prompts shown."""
    output, prompts = [], []

    def read(prompt):
        prompts.append(prompt)
        return ""

    console = Console(interactive, write=output.append, read=read)
    main.run_story(console, random.Random(seed), np.random.default_rng(seed))
    return "\n".join(output), prompts


def without_times(text):
    return re.sub(r"N: +[\d.]+ s|~10\^\d+ years", "", text)


class StoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text, cls.prompts = run_story(seed=42)

    def test_acts_run_in_order(self):
        titles = re.findall(r"^(ACT \d|SUMMARY)", self.text, re.MULTILINE)
        self.assertEqual(titles, ["ACT 1", "ACT 2", "ACT 3", "SUMMARY"])

    def test_act_1_alice_reads_the_message(self):
        self.assertIn(f'session key recovered: True, message: "{config.MESSAGE}"', self.text)

    def test_act_2_eve_breaks_rsa(self):
        self.assertRegex(self.text, r"=> N = 391 = (17 x 23|23 x 17)")
        self.assertIn("(correct: True)", self.text)
        self.assertIn(f'message    : "{config.MESSAGE}"', self.text)

    def test_act_3_detects_eve_and_then_shares_a_key(self):
        detected = self.text.index("Someone is listening")
        shared = self.text.index("Error rate is clean")
        self.assertLess(detected, shared)
        self.assertEqual(self.text.count("Someone is listening"), 1)
        self.assertIn(f'Alice reads: "{config.MESSAGE}"', self.text)

    def test_same_seed_gives_the_same_story(self):
        repeated, _ = run_story(seed=42)
        self.assertEqual(without_times(repeated), without_times(self.text))

    def test_works_with_other_seeds(self):
        for seed in range(5):
            with self.subTest(seed=seed):
                text, _ = run_story(seed)
                self.assertIn("(correct: True)", text)
                self.assertIn(f'Alice reads: "{config.MESSAGE}"', text)

    def test_does_not_pause_by_default(self):
        self.assertEqual(self.prompts, [])

    def test_step_mode_pauses_after_each_act(self):
        _, prompts = run_story(seed=42, interactive=True)
        self.assertEqual(len(prompts), 3)


class EntryPointTest(unittest.TestCase):
    def test_main_prints_the_story(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main.main(["--seed", "42"])
        self.assertIn("SUMMARY", output.getvalue())

    def test_shor_failure_ends_with_a_clear_message(self):
        with mock.patch("main.run_story", side_effect=ShorError("try another seed")):
            with self.assertRaises(SystemExit) as caught:
                main.main([])
        self.assertEqual(caught.exception.code, "try another seed")
