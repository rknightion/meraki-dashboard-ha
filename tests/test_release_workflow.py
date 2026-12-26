import os
import subprocess
from pathlib import Path

import yaml


def test_release_notes_installation_is_idempotent(tmp_path: Path) -> None:
    workflow_path = Path(__file__).resolve().parents[1] / ".github/workflows/release-please.yml"
    workflow = yaml.safe_load(workflow_path.read_text(encoding="utf-8"))
    notes_script = next(
        step["run"]
        for step in workflow["jobs"]["upload-assets"]["steps"]
        if "gh release edit " in step.get("run", "")
    )

    # Exercise the workflow's shell step with a local release in place of GitHub.
    release_body = tmp_path / "release.md"
    changelog = b"## What's changed\n\n- A synthetic release entry.\n"
    release_body.write_bytes(changelog)
    gh = tmp_path / "gh"
    gh.write_text(
        """#!/bin/bash -e
case "$1 $2" in
    "release view") cat "$RELEASE_BODY"; printf '\\n' ;;
    "release edit") test "$4" = "--notes-file"; cp "$5" "$RELEASE_BODY" ;;
    *) exit 2 ;;
esac
""",
        encoding="utf-8",
    )
    gh.chmod(0o755)
    env = {
        "PATH": f"{tmp_path}{os.pathsep}{os.defpath}",
        "HOME": str(tmp_path),
        "RELEASE_BODY": str(release_body),
        "NEEDS_RELEASE_PLEASE_OUTPUTS_TAG_NAME": "v0.0.1",
    }
    command = ["bash", "-e", "-c", notes_script]

    subprocess.run(command, cwd=tmp_path, env=env, check=True, timeout=10)
    first_body = release_body.read_bytes()
    subprocess.run(command, cwd=tmp_path, env=env, check=True, timeout=10)

    assert release_body.read_bytes() == first_body, "A release notes rerun changed the body"
    assert first_body.startswith(changelog)
    assert first_body.splitlines().count(b"## Installation") == 1
    assert b"`meraki_dashboard.zip`" in first_body
    assert b"`custom_components/meraki_dashboard/`" in first_body
