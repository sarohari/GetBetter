from __future__ import annotations


def normalize_username(username: str) -> str:
    return username.strip().casefold()
