"""Regression checks for generated entity reference documentation."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from homeassistant.components.switch import SwitchDeviceClass

from custom_components.meraki_dashboard.const import MT_SWITCH_OUTLET, SENSOR_TYPE_MT

REPO_ROOT = Path(__file__).resolve().parents[1]
GENERATOR_PATH = REPO_ROOT / "scripts" / "generate_docs.py"
DOCS_PATH = REPO_ROOT / "docs" / "supported-entities.md"


def _section_lines(markdown: str, heading: str) -> list[str]:
    """Return lines belonging to a level-2 markdown section."""
    lines = markdown.splitlines()
    start_marker = f"## {heading}"
    try:
        start = lines.index(start_marker) + 1
    except ValueError as err:
        raise AssertionError(f"Missing '{start_marker}' section in {DOCS_PATH}") from err

    end = len(lines)
    for idx in range(start, len(lines)):
        if lines[idx].startswith("## "):
            end = idx
            break
    return lines[start:end]


def _parse_markdown_table(lines: list[str], start_index: int = 0) -> list[dict[str, str]]:
    """Parse the first markdown table starting at or after start_index."""
    table_lines: list[str] = []
    for line in lines[start_index:]:
        if line.startswith("|"):
            table_lines.append(line)
        elif table_lines:
            break

    assert len(table_lines) >= 3, "Expected markdown table header, separator, and at least one row"
    headers = [cell.strip() for cell in table_lines[0].strip("|").split("|")]
    rows: list[dict[str, str]] = []
    for row_line in table_lines[2:]:
        cells = [cell.strip() for cell in row_line.strip("|").split("|")]
        rows.append(dict(zip(headers, cells, strict=True)))
    return rows


def test_supported_entities_includes_mt40_outlet_switch() -> None:
    """Generated entity reference stays current and includes the MT40 outlet switch."""
    result = subprocess.run(
        [sys.executable, str(GENERATOR_PATH), "--check"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr

    markdown = DOCS_PATH.read_text(encoding="utf-8")

    switches_section = _section_lines(markdown, "Switches")
    switch_rows = _parse_markdown_table(switches_section)
    outlet_rows = [row for row in switch_rows if row.get("Key") == MT_SWITCH_OUTLET]
    assert len(outlet_rows) == 1, f"Expected '{MT_SWITCH_OUTLET}' row in Switches table"
    assert outlet_rows[0]["Name"] == "Outlet"
    assert outlet_rows[0]["Device Class"] == (SwitchDeviceClass.OUTLET.name or "OUTLET")

    coverage_section = _section_lines(markdown, "Coverage Summary")
    platform_idx = coverage_section.index("Totals by platform:")
    platform_rows = {
        row["Platform"]: int(row["Count"])
        for row in _parse_markdown_table(coverage_section, platform_idx)
    }
    assert platform_rows.get("Switches") == len(switch_rows)
    assert platform_rows["Switches"] >= 1

    device_idx = coverage_section.index("Totals by device type:")
    device_rows = {
        row["Device Type"]: row for row in _parse_markdown_table(coverage_section, device_idx)
    }
    mt_row = device_rows[SENSOR_TYPE_MT]
    assert "Switches" in mt_row, "Expected 'Switches' column in Totals by device type table"
    assert int(mt_row["Switches"]) >= 1
    assert int(mt_row["Sensors"]) + int(mt_row["Binary Sensors"]) + int(mt_row["Events"]) + int(
        mt_row["Switches"]
    ) == int(mt_row["Total"])
