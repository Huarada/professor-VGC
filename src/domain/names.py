"""Name normalization shared by every layer.

Usage data (Smogon Chaos) names abilities, items and moves by id
(``"lifeorb"``, ``"friendguard"``) while battle logs use display names
(``"Life Orb"``); compare them by id, never by raw string.
"""

from __future__ import annotations

import re
from collections.abc import Iterable


def to_id(text: str | None) -> str:
    """Showdown-style id: lowercase alphanumerics only (``"Sunny Day"`` -> ``"sunnyday"``)."""
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def megas_of(species: str, names: Iterable[str]) -> list[str]:
    """The Megas of ``species`` among ``names``. Some add a gender (Meowstic-M-Mega), and Floette-Eternal's is Floette-Mega."""
    base = "Floette" if species == "Floette-Eternal" else species
    return [name for name in names if re.fullmatch(rf"{re.escape(base)}(?:-[MF])?-Mega(?:-[XYZ])?", name)]
