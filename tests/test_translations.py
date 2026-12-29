"""Tests for translation parity and localized config/options flow text."""

from __future__ import annotations

import json
import string
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import config_validation as cv
from pytest_homeassistant.common import MockConfigEntry

from custom_components.meraki_dashboard.config_flow import HUB_SELECTION_DONE
from custom_components.meraki_dashboard.const import (
    CONF_API_KEY,
    CONF_BASE_URL,
    CONF_HUB_SELECTION,
    CONF_ORGANIZATION_ID,
    CONF_SELECTED_DEVICES,
    DEFAULT_BASE_URL,
    DOMAIN,
    SENSOR_TYPE_MT,
)
from tests.builders import MerakiDeviceBuilder

INTEGRATION_DIR = Path(__file__).parents[1] / "custom_components" / "meraki_dashboard"
TRANSLATIONS_DIR = INTEGRATION_DIR / "translations"
LOCALES = ("en", "de", "es", "fr")

_CUSTOM_URL_PHRASES = (
    "custom base url",
    "benutzerdefinierte basis-url",
    "url base personalizada",
    "url de base personnalisée",
)

_STALE_MULTI_DEVICE_PHRASES = (
    "ausgewählten typen",
    "client-anzahl",
    "je nach gerätetyp",
    "otros tipos de dispositivo",
    "lizenzen",
    "licencias",
    "licences",
)


def _load_json(path: Path) -> dict:
    """Load a JSON file as a dictionary."""
    return json.loads(path.read_text(encoding="utf-8"))


def _flatten(data: dict, prefix: str = "") -> dict[str, str]:
    """Flatten nested translation dictionaries into dotted key paths."""
    flat: dict[str, str] = {}
    for key, value in data.items():
        dotted = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            flat.update(_flatten(value, dotted))
        else:
            flat[dotted] = str(value)
    return flat


def _extract_placeholders(template: str) -> set[str]:
    """Return all Python format placeholder field names in a template string."""
    return {field_name for _, field_name, _, _ in string.Formatter().parse(template) if field_name}


def test_translation_key_and_placeholder_parity() -> None:
    """Ensure strings.json and all locale files share identical keys and placeholders."""
    strings_data = _load_json(INTEGRATION_DIR / "strings.json")
    en_data = _load_json(TRANSLATIONS_DIR / "en.json")
    assert strings_data == en_data, "strings.json and translations/en.json must stay identical"

    expected_flat = _flatten(strings_data)
    expected_keys = set(expected_flat)

    for key in strings_data.get("common", {}):
        assert cv.slug(key) == key

    for locale in LOCALES:
        locale_data = _load_json(TRANSLATIONS_DIR / f"{locale}.json")
        locale_flat = _flatten(locale_data)
        locale_keys = set(locale_flat)

        missing = expected_keys - locale_keys
        extra = locale_keys - expected_keys
        assert not missing, f"{locale}.json is missing keys: {sorted(missing)}"
        assert not extra, f"{locale}.json has stale extra keys: {sorted(extra)}"

        for key in sorted(expected_keys):
            expected_placeholders = _extract_placeholders(expected_flat[key])
            actual_placeholders = _extract_placeholders(locale_flat[key])
            assert actual_placeholders == expected_placeholders, (
                f"{locale}.json placeholder mismatch for {key}: "
                f"expected {sorted(expected_placeholders)}, got {sorted(actual_placeholders)}"
            )


@pytest.mark.parametrize(
    "path",
    [INTEGRATION_DIR / "strings.json", *(TRANSLATIONS_DIR / f"{loc}.json" for loc in LOCALES)],
)
def test_translation_cannot_connect_omits_custom_base_url(path: Path) -> None:
    """Ensure options.error.cannot_connect reflects regional selection, not a custom base URL."""
    data = _load_json(path)
    message = data["options"]["error"]["cannot_connect"].lower()
    for phrase in _CUSTOM_URL_PHRASES:
        assert phrase not in message, f"{path.name} still mentions {phrase!r}: {message}"


@pytest.mark.parametrize(
    "path",
    [INTEGRATION_DIR / "strings.json", *(TRANSLATIONS_DIR / f"{loc}.json" for loc in LOCALES)],
)
def test_translation_setup_and_options_mt_only_copy(path: Path) -> None:
    """Ensure setup and options translations do not retain stale multi-device or license copy."""
    data = _load_json(path)
    scoped = {
        **_flatten(data["config"], "config"),
        **_flatten(data["options"], "options"),
    }
    for key, text in scoped.items():
        lowered = text.lower()
        for phrase in _STALE_MULTI_DEVICE_PHRASES:
            assert phrase not in lowered, f"{path.name} {key} has stale wording {phrase!r}: {text}"


@pytest.mark.parametrize(
    "path",
    [INTEGRATION_DIR / "strings.json", *(TRANSLATIONS_DIR / f"{loc}.json" for loc in LOCALES)],
)
def test_reauth_description_includes_organization_name(path: Path) -> None:
    """Ensure reauth description renders the {organization_name} placeholder in every locale."""
    data = _load_json(path)
    description = data["config"]["step"]["reauth"]["description"]
    assert "organization_name" in _extract_placeholders(description), (
        f"{path.name} config.step.reauth.description omits {{organization_name}}: {description}"
    )


@pytest.mark.usefixtures("enable_custom_integrations")
@pytest.mark.parametrize(
    ("locale", "finish_keyword"),
    [
        ("en", "Finish"),
        ("de", "Fertig"),
        ("es", "Finalizar"),
        ("fr", "Terminer"),
    ],
)
async def test_options_flow_localized_hub_list_and_finish_option(
    hass: HomeAssistant,
    locale: str,
    finish_keyword: str,
) -> None:
    """Ensure options flow localizes dynamic prose, device labels, and Finish option."""
    hass.config.language = locale
    unknown_selected_serial = "Q2XX-0002-0002"
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Test Organization",
        data={
            CONF_API_KEY: "0123456789abcdef0123456789abcdef01234567",
            CONF_ORGANIZATION_ID: "123456",
            CONF_BASE_URL: DEFAULT_BASE_URL,
        },
        options={CONF_SELECTED_DEVICES: [unknown_selected_serial]},
        entry_id="test_localized_options",
    )
    entry.add_to_hass(hass)

    mt_hub = SimpleNamespace(
        device_type=SENSOR_TYPE_MT,
        hub_name="Main Site - MT",
        network_name="Main Site",
        devices=[MagicMock()],
        discovered_devices=[
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_serial("Q2XX-0001-0001")
            .with_model("MT11")
            .with_name("Temp Sensor")
            .build(),
        ],
    )

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "organization_hub": MagicMock(),
        "network_hubs": {
            "N_100_MT": mt_hub,
        },
    }

    init_result = await hass.config_entries.options.async_init(entry.entry_id)
    assert init_result["type"] == FlowResultType.FORM
    assert init_result["step_id"] == "init"

    init_placeholders = init_result["description_placeholders"]
    assert init_placeholders is not None
    selected_options = init_result["data_schema"].schema[CONF_SELECTED_DEVICES].config["options"]
    selected_labels = [opt["label"] for opt in selected_options]

    if locale != "en":
        assert "MT - Environmental Sensors" not in init_placeholders["hub_list"]
        assert " devices" not in init_placeholders["hub_list"]
        assert "Network-Specific Settings" not in init_placeholders["hub_settings_explanation"]
        assert "After saving this screen" not in init_placeholders["hub_settings_explanation"]
        for label in selected_labels:
            assert "Environmental Sensors" not in label
            assert "Unknown Network" not in label
            assert "Unknown Device" not in label

    hub_select_result = await hass.config_entries.options.async_configure(
        init_result["flow_id"],
        user_input={},
    )
    assert hub_select_result["type"] == FlowResultType.FORM
    assert hub_select_result["step_id"] == "hub_select"

    hub_options = hub_select_result["data_schema"].schema[CONF_HUB_SELECTION].config["options"]
    done_option = next(opt for opt in hub_options if opt["value"] == HUB_SELECTION_DONE)
    assert done_option["label"].startswith(finish_keyword)

    steps = _load_json(TRANSLATIONS_DIR / f"{locale}.json")["options"]["step"]
    descriptions = {
        "init": init_placeholders["hub_settings_explanation"],
        "hub_select": steps["hub_select"]["description"],
    }
    missing_finish = [step for step, text in descriptions.items() if finish_keyword not in text]
    assert not missing_finish, f"{locale}: missing Finish instruction on {missing_finish}"

    hub_select_placeholders = hub_select_result["description_placeholders"]
    assert hub_select_placeholders is not None
    if locale != "en":
        assert " devices" not in hub_select_placeholders["hub_list"]
        assert "Environmental Sensors" not in hub_select_placeholders["hub_list"]
        for opt in hub_options:
            assert "Environmental Sensors" not in opt["label"]
            assert " devices" not in opt["label"]

    hub_settings_result = await hass.config_entries.options.async_configure(
        hub_select_result["flow_id"],
        user_input={CONF_HUB_SELECTION: "N_100_MT"},
    )
    assert hub_settings_result["type"] == FlowResultType.FORM
    assert hub_settings_result["step_id"] == "hub_settings"
    settings_placeholders = hub_settings_result["description_placeholders"]
    assert settings_placeholders is not None
    if locale != "en":
        assert settings_placeholders["device_label"] != "Environmental Sensors"
    else:
        assert settings_placeholders["device_label"] == "Environmental Sensors"


@pytest.mark.usefixtures("enable_custom_integrations")
@pytest.mark.parametrize("locale", LOCALES)
async def test_options_flow_localized_empty_hubs_fallback(
    hass: HomeAssistant,
    locale: str,
) -> None:
    """Ensure empty-hubs fallback text in options flow is localized."""
    hass.config.language = locale
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Empty Organization",
        data={
            CONF_API_KEY: "0123456789abcdef0123456789abcdef01234567",
            CONF_ORGANIZATION_ID: "123456",
            CONF_BASE_URL: DEFAULT_BASE_URL,
        },
        options={},
        entry_id="test_localized_empty_hubs",
    )
    entry.add_to_hass(hass)
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "organization_hub": MagicMock(),
        "network_hubs": {},
    }

    init_result = await hass.config_entries.options.async_init(entry.entry_id)
    assert init_result["type"] == FlowResultType.FORM
    assert init_result["step_id"] == "init"

    placeholders = init_result["description_placeholders"]
    assert placeholders is not None
    assert placeholders["hub_list"]
    if locale != "en":
        assert "No networks configured yet" not in placeholders["hub_list"]
