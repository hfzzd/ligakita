"""Penyimpanan liga sebagai berkas JSON.

Satu liga = satu berkas `.liga.json`. Formatnya sengaja dibuat mudah
dibaca manusia supaya pengurus liga bisa memeriksa atau memperbaiki
datanya dengan editor teks biasa.
"""

from __future__ import annotations

import json

from .model import Liga


def simpan(liga: Liga, path: str) -> None:
    """Simpan liga ke berkas JSON (indent 2, UTF-8)."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(liga.ke_dict(), f, ensure_ascii=False, indent=2)
        f.write("\n")


def muat(path: str) -> Liga:
    """Muat liga dari berkas JSON.

    FileNotFoundError bila berkas tidak ada, ValueError bila isinya
    bukan JSON liga yang sah.
    """
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise
    except json.JSONDecodeError as e:
        raise ValueError(f"Berkas '{path}' bukan JSON yang sah: {e}") from e
    try:
        return Liga.dari_dict(data)
    except (KeyError, TypeError, AttributeError) as e:
        raise ValueError(f"Berkas '{path}' bukan data liga yang sah: {e}") from e
