"""Поліморфне завантаження даних через functools.singledispatch."""

from __future__ import annotations

import csv
import io
import json
from functools import singledispatch
from pathlib import Path
from typing import Any

Records = list[dict[str, Any]]


def _read_text_path(path: Path) -> Records:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".csv":
        return list(csv.DictReader(io.StringIO(text)))
    return json.loads(text)  # type: ignore[no-any-return]


@singledispatch
def load_inventory(src: Any) -> Records:
    """Єдина точка входу: str / Path / відкритий файл / list[dict]."""
    raise TypeError(f"Unsupported type: {type(src)!r}")


@load_inventory.register
def _(src: str) -> Records:
    s = src.strip()
    if s.startswith("["):
        return json.loads(s)  # type: ignore[no-any-return]
    if s.lower().endswith(".csv"):
        return _read_text_path(Path(s))
    if "\n" in s and "," in s and not s.lower().endswith(".json"):
        return list(csv.DictReader(io.StringIO(s)))  # CSV-рядок
    return _read_text_path(Path(s))


@load_inventory.register
def _(src: Path) -> Records:
    return _read_text_path(src)


@load_inventory.register
def _(src: io.TextIOBase) -> Records:
    text = src.read()
    if text.lstrip().startswith("["):
        return json.loads(text)  # type: ignore[no-any-return]
    return list(csv.DictReader(io.StringIO(text)))


@load_inventory.register
def _(src: list) -> Records:  # type: ignore[type-arg]
    if src and not isinstance(src[0], dict):
        raise ValueError("Expected list of dicts")
    return src
