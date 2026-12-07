# Código generado de manera asistida con inteligencia artificial (Claude, de Anthropic).

"""Text output, kept apart from the simulation logic."""

from __future__ import annotations

from typing import Callable


class Console:
    WIDTH = 74

    def __init__(
        self,
        interactive: bool = False,
        write: Callable[[str], None] = print,
        read: Callable[[str], str] = input,
    ) -> None:
        self._interactive = interactive
        self._write = write
        self._read = read

    def banner(self, title: str) -> None:
        rule = "=" * self.WIDTH
        self._write(f"\n{rule}\n{title}\n{rule}")

    def step(self, text: str) -> None:
        self._write(f"\n> {text}")

    def line(self, text: str) -> None:
        self._write(text)

    def pause(self) -> None:
        if self._interactive:
            self._read("\n[Enter for the next act] ")
