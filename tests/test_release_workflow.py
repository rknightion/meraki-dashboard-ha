"""Regression and contract coverage for the release workflow and zip packaging."""

import os
import re
import shutil
import subprocess
from pathlib import Path
from zipfile import ZipFile

import yaml

_REPO_ROOT = Path(__file__).resolve().parents[1]
_WORKFLOW = _REPO_ROOT / ".github/workflows/release-please.yml"
_JUSTFILE = _REPO_ROOT / "justfile"
_SHA_PIN_RE = re.compile(r"^[^@]+@[0-9a-f]{40}$")


def _create_synthetic_integration(root: Path) -> None:
    """Create a minimal integration tree with files that packaging must exclude."""
    integration = root / "custom_components/meraki_dashboard"
    (integration / "translations").mkdir(parents=True)
    (integration / "sub/__pycache__").mkdir(parents=True)
    (integration / "__pycache__").mkdir()
    (integration / "manifest.json").write_text('{"domain": "meraki_dashboard"}\n', encoding="utf-8")
    (integration / "translations/en.json").write_text("{}\n", encoding="utf-8")
    (integration / "__pycache__/cached.pyc").write_text("ignored", encoding="utf-8")
    (integration / "sub/__pycache__/nested.pyc").write_text("ignored", encoding="utf-8")
    (integration / "top.pyc").write_text("ignored", encoding="utf-8")
    (integration / ".DS_Store").write_text("ignored", encoding="utf-8")
    (integration / "sub/.DS_Store").write_text("ignored", encoding="utf-8")


def test_release_workflow_concurrency_checkout_permissions_and_pins() -> None:
    """Guard release concurrency, tag checkout, least-privilege permissions, and SHA pins."""
    workflow = yaml.safe_load(_WORKFLOW.read_text(encoding="utf-8"))

    assert workflow["concurrency"]["cancel-in-progress"] is False
    assert "github.ref" in workflow["concurrency"]["group"]
    assert workflow["permissions"] in ({}, {"contents": "read"})

    release_job = workflow["jobs"]["release-please"]
    assert "attestations" not in release_job["permissions"]

    upload_job = workflow["jobs"]["upload-assets"]
    assert upload_job["permissions"] == {
        "contents": "write",
        "id-token": "write",
        "attestations": "write",
    }

    for job in workflow["jobs"].values():
        for step in job["steps"]:
            uses = step.get("uses")
            if uses is not None:
                assert _SHA_PIN_RE.match(uses), f"Action {uses!r} must be pinned to a 40-char SHA"
            run_script = step.get("run")
            if run_script is not None:
                assert "${{" not in run_script, (
                    f"Step {step.get('name')!r} interpolates an expression directly in run:"
                )

    checkout_step = next(
        step
        for step in upload_job["steps"]
        if str(step.get("uses", "")).startswith("actions/checkout@")
    )
    assert checkout_step["with"]["ref"] == "refs/tags/${{ needs.release-please.outputs.tag_name }}"
    assert checkout_step["with"]["persist-credentials"] is False

    attest_step = next(
        step
        for step in upload_job["steps"]
        if str(step.get("uses", "")).startswith("actions/attest-build-provenance@")
    )
    assert attest_step["with"]["subject-checksums"] == "SHA256SUMS"


def test_release_upload_assets_builds_zip_checksum_and_bundle(tmp_path: Path) -> None:
    """Build the flat HACS zip, generate SHA256SUMS, and upload the provenance bundle."""
    workflow = yaml.safe_load(_WORKFLOW.read_text(encoding="utf-8"))
    steps = workflow["jobs"]["upload-assets"]["steps"]
    create_zip_script = next(
        step["run"] for step in steps if step.get("name") == "Create integration zip"
    )
    upload_script = next(
        step["run"] for step in steps if "gh release upload " in step.get("run", "")
    )

    _create_synthetic_integration(tmp_path)

    bundle_src = tmp_path / "runner-temp-bundle.jsonl"
    bundle_src.write_text('{"_type":"https://in-toto.io/Statement/v1"}\n', encoding="utf-8")

    uploaded_log = tmp_path / "uploaded_args.txt"
    gh = tmp_path / "gh"
    gh.write_text(
        """#!/bin/bash
set -euo pipefail
printf '%s\\n' "$*" > uploaded_args.txt
""",
        encoding="utf-8",
    )
    gh.chmod(0o700)

    env = {
        "HOME": str(tmp_path),
        "PATH": f"{tmp_path}{os.pathsep}{os.environ.get('PATH', os.defpath)}",
        "GITHUB_WORKSPACE": str(tmp_path),
        "NEEDS_RELEASE_PLEASE_OUTPUTS_VERSION": "1.2.3",
        "NEEDS_RELEASE_PLEASE_OUTPUTS_TAG_NAME": "v1.2.3",
        "BUNDLE_PATH": str(bundle_src),
    }

    subprocess.run(
        ["/bin/bash", "-e", "-c", create_zip_script],
        cwd=tmp_path,
        env=env,
        check=True,
        timeout=10,
    )

    zip_path = tmp_path / "meraki_dashboard.zip"
    sha_path = tmp_path / "SHA256SUMS"
    assert zip_path.is_file()
    assert sha_path.is_file()

    with ZipFile(zip_path) as archive:
        names = {entry.filename for entry in archive.infolist() if not entry.is_dir()}
    assert names == {"manifest.json", "translations/en.json"}

    assert sha_path.read_text(encoding="utf-8").strip().endswith("  meraki_dashboard.zip")
    sha256sum = shutil.which("sha256sum")
    assert sha256sum is not None, "sha256sum is required to verify the release checksum"
    subprocess.run(
        [sha256sum, "-c", sha_path.name],
        cwd=tmp_path,
        env=env,
        check=True,
        timeout=10,
    )

    subprocess.run(
        ["/bin/bash", "-e", "-c", upload_script],
        cwd=tmp_path,
        env=env,
        check=True,
        timeout=10,
    )

    bundle_dest = tmp_path / "SHA256SUMS.intoto.jsonl"
    assert bundle_dest.read_text(encoding="utf-8") == bundle_src.read_text(encoding="utf-8")
    assert uploaded_log.read_text(encoding="utf-8").strip() == (
        "release upload v1.2.3 meraki_dashboard.zip SHA256SUMS SHA256SUMS.intoto.jsonl --clobber"
    )


def test_just_build_matches_hacs_flat_zip_layout(tmp_path: Path) -> None:
    """Package dist/meraki_dashboard.zip with manifest.json at the archive root."""
    just_bin = shutil.which("just")
    assert just_bin is not None, "just is required to run the build recipe"

    _create_synthetic_integration(tmp_path)
    (tmp_path / "justfile").write_text(_JUSTFILE.read_text(encoding="utf-8"), encoding="utf-8")

    subprocess.run(
        [just_bin, "build"],
        cwd=tmp_path,
        env={"HOME": str(tmp_path), "PATH": os.environ.get("PATH", os.defpath)},
        check=True,
        timeout=10,
    )

    zip_path = tmp_path / "dist/meraki_dashboard.zip"
    assert zip_path.is_file()
    with ZipFile(zip_path) as archive:
        names = {entry.filename for entry in archive.infolist() if not entry.is_dir()}
    assert names == {"manifest.json", "translations/en.json"}


def test_release_notes_installation_is_idempotent(tmp_path: Path) -> None:
    """Preserve original release notes and append one verified-install section."""
    workflow = yaml.safe_load(_WORKFLOW.read_text(encoding="utf-8"))
    notes_script = next(
        step["run"]
        for step in workflow["jobs"]["upload-assets"]["steps"]
        if "gh release edit " in step.get("run", "")
    )

    # Exercise the workflow's shell step with a local release in place of GitHub.
    release_body = tmp_path / "release.md"
    changelog = b"## What's changed\n\n- Keep `## Installation` when it appears in running text.\n"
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
    installation = first_body.partition(b"\n## Installation\n")[2]
    assert b"`meraki_dashboard.zip`" in installation
    assert b"`custom_components/meraki_dashboard/`" in installation
    assert b"`SHA256SUMS`" in installation
    assert b"`SHA256SUMS.intoto.jsonl`" in installation
