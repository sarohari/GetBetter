from __future__ import annotations

import os
from pathlib import Path


def database_path_for_environment(environment: str, instance_path: str) -> Path:
    configured = os.getenv("DATABASE_PATH")
    if configured:
        return Path(configured).expanduser().resolve()
    if environment == "production":
        return (Path.home() / "data" / "hitchstep.sqlite3").resolve()
    return (Path(instance_path) / "hitchstep.sqlite3").resolve()
