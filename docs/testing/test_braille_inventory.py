"""The committed braille table matches a fresh run of the generator.

Run from the repository root, with the package installed::

    pytest docs/testing/test_braille_inventory.py

The default ``pytest -q`` run collects ``tests/`` only.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from braille_inventory import check


def test_committed_table_matches_generator():
    assert check() == 0
