set shell := ["bash", "-euo", "pipefail", "-c"]

meraki_spec_url := "https://raw.githubusercontent.com/meraki/openapi/master/openapi/spec3.json"

# Show the task surface.
default:
    @just --list

# Install project dependencies and pre-commit hooks.
setup:
    uv sync --locked --all-extras
    uv run --locked pre-commit install
    uv run --locked pre-commit install --hook-type commit-msg
    @echo "Development environment ready — run 'just --list' to see available tasks"

# Prepare locked development dependencies for Cursor Cloud.
[group('dev')]
cloud-bootstrap:
    uv sync --all-extras --locked --python 3.14 --managed-python --compile-bytecode

# Format code with Ruff and autofix lint findings.
[group('check')]
fmt:
    uv run --locked ruff check --fix .
    uv run --locked ruff format .

# Verify formatting is clean without mutating files.
[group('check')]
[no-exit-message]
fmt-check:
    uv run --locked ruff format --check .
    just --fmt --check

# Run static analysis with Ruff and Bandit.
[group('check')]
[no-exit-message]
lint:
    uv run --locked ruff check .
    uv run --locked bandit -c pyproject.toml -r custom_components

# Type-check the integration, tests and project tools.
[group('check')]
[no-exit-message]
typecheck:
    uv run --locked ty check

# Run the integration tests; use just test '-k pattern' or just test tests/test_sensor.py.
[group('check')]
[no-exit-message]
test filter="":
    uv run --locked pytest {{ filter }} -vv

# Run the API-drift tool's unit tests without coverage.
[group('check')]
[no-exit-message]
test-tools:
    PYTHONPATH=tools uv run --locked python -m pytest tools/apidrift/tests/ --no-cov --tb=short

# Generate entity documentation from code.
[group('gen')]
gen:
    uv run --locked python scripts/generate_docs.py

# Fail when generated entity documentation differs from the checked-in file.
[group('gen')]
[no-exit-message]
gen-check:
    uv run --locked python scripts/generate_docs.py --check

# Run the CI docs check (page kinds, links and docs.toml navigation) using the pin in .github/workflows/tests.yml.
[group('check')]
[no-exit-message]
docs-check:
    #!/usr/bin/env bash
    set -euo pipefail
    pin="$(sed -nE "s|^[[:space:]]*(-[[:space:]]*)?uses:[[:space:]]*['\"]?rknightion/[.]github/[.]github/actions/docs-check@([0-9A-Za-z._-]+).*|\2|p" .github/workflows/tests.yml | head -n1 || true)"
    if [ -z "$pin" ]; then
        echo "docs-check: no docs-check pin found in .github/workflows/tests.yml" >&2
        exit 1
    fi
    (
        cache_dir="${UV_CACHE_DIR:-}"
        for name in "${!UV_@}"; do unset "$name"; done
        if [ -n "$cache_dir" ]; then export UV_CACHE_DIR="$cache_dir"; fi
        exec uv run --no-config --quiet "https://raw.githubusercontent.com/rknightion/.github/${pin}/.github/actions/docs-check/docs_check.py"
    )

# Run the complete local gate.
[group('check')]
check: fmt-check lint typecheck test test-tools gen-check docs-check

# Run dependency and static-security scans.
[group('check')]
audit:
    uv run --locked bandit -c pyproject.toml -r custom_components

# Compare the consumed Meraki API surface against the live specification.
[group('check')]
api-drift:
    PYTHONPATH=tools uv run --locked python -m apidrift --baseline spec/meraki-openapi.json.gz --live-url "{{ meraki_spec_url }}" --src custom_components/meraki_dashboard --format md

# Re-vendor the Meraki OpenAPI baseline specification.
[group('gen')]
refresh-meraki-spec:
    curl -fsSL "{{ meraki_spec_url }}" -o /tmp/meraki-spec3.json
    python3 -c "import json; print('info.version =', json.load(open('/tmp/meraki-spec3.json'))['info']['version'])"
    gzip -9 -c /tmp/meraki-spec3.json > spec/meraki-openapi.json.gz
    @echo "Vendored spec/meraki-openapi.json.gz — update the version note in spec/README.md"

# Package the integration as dist/meraki_dashboard.zip.
[group('build')]
build:
    rm -rf dist
    mkdir -p dist
    cd custom_components/meraki_dashboard && zip -r ../../dist/meraki_dashboard.zip ./ -x "*.pyc" "__pycache__/*" "*/__pycache__/*" ".DS_Store" "*/.DS_Store"
    @echo "Package created: dist/meraki_dashboard.zip"

# Remove reproducible build artifacts and caches.
[group('dev')]
clean:
    rm -rf build dist *.egg-info .coverage htmlcov .pytest_cache .ruff_cache coverage.xml bandit-report.json
    find . -type d -name "__pycache__" -exec rm -rf {} +

# Generate an HTML coverage report.
[group('dev')]
coverage:
    uv run --locked pytest --cov=custom_components.meraki_dashboard --cov-report=html
    @echo "Coverage report generated in htmlcov/index.html"

# Run pre-commit hooks against all tracked files.
[group('dev')]
pre-commit:
    uv run --locked pre-commit run --all-files

# Update pinned pre-commit hook revisions.
[group('dev')]
pre-commit-update:
    uv run --locked pre-commit autoupdate

# Upgrade the lockfile and list outdated packages.
[group('dev')]
deps-update:
    uv lock --upgrade
    uv pip list --outdated

# Start a local Home Assistant instance against this checkout.
[group('dev')]
dev:
    ./scripts/develop

# Watch source files and rerun tests on changes.
[group('dev')]
[script('bash')]
test-watch:
    command -v watchmedo >/dev/null 2>&1 || (echo "Installing watchdog..." && uv add --dev watchdog)
    uv run watchmedo shell-command --patterns="*.py" --recursive --command='clear && uv run pytest -x' custom_components tests

# Scaffold a new platform module from sensor.py.
[group('dev')]
[script('bash')]
new-platform:
    read -p "Platform name (e.g., switch, climate): " platform
    cp custom_components/meraki_dashboard/sensor.py "custom_components/meraki_dashboard/${platform}.py"
    echo "Created custom_components/meraki_dashboard/${platform}.py"
    echo "Remember to:"
    echo "  1. Update PLATFORMS in __init__.py"
    echo "  2. Implement the platform-specific logic"
    echo "  3. Add tests in tests/test_${platform}.py"

# GitHub issues and the rknightion Project; maintainers only (needs the tracker tools and credentials)
[group('tracker')]
[positional-arguments]
tracker *args:
    #!/usr/bin/env bash
    set -euo pipefail
    export TRACKER_REPO=rknightion/meraki-dashboard-ha TRACKER_PROJECT_OWNER=rknightion TRACKER_PROJECT=7
    export TRACKER_ISSUE_IDENTITY=app TRACKER_PROJECT_IDENTITY=user
    exec tracker-with-token "$@"

# print the issue a legacy board id (MDH-0001) became
[group('tracker')]
issue id:
    TRACKER_REPO=rknightion/meraki-dashboard-ha tracker legacy {{ quote(id) }}
