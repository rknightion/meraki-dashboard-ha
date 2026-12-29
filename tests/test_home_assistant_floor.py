"""Contract coverage for the Home Assistant release line tested in CI."""

import json
import tomllib
from pathlib import Path


def test_hacs_minimum_matches_locked_home_assistant_release_line() -> None:
    """A monthly lock bump requires a deliberate change to the HACS floor."""
    root = Path(__file__).resolve().parents[1]
    minimum = json.loads((root / "hacs.json").read_text(encoding="utf-8"))["homeassistant"]
    lock = tomllib.loads((root / "uv.lock").read_text(encoding="utf-8"))
    locked = next(
        package["version"] for package in lock["package"] if package["name"] == "homeassistant"
    )

    assert minimum.split(".")[:2] == locked.split(".")[:2], (
        f"hacs.json sets the Home Assistant minimum to {minimum}, but uv.lock pins {locked}. "
        "Keep them on the same year.month release line; move the HACS floor deliberately."
    )
