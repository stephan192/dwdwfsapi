"""Deterministic bioweather parser tests using captured DWD responses."""

from datetime import UTC, datetime

import pytest

from dwdwfsapi import DwdBioWeatherAPI

# pylint: disable-next=relative-beyond-top-level
from .snapshot_urls import install_snapshot_get

FORECAST_NAMES = {
    1: "allgemeine Befindensbeeinträchtigungen",
    2: "Asthma",
    3: "Herz- und Kreislaufgeschehen (hypotone Form)",
    4: "Herz- und Kreislaufgeschehen (hypertone Form)",
    5: "rheumatische Beschwerden (degenerativ)",
    6: "rheumatische Beschwerden (entzündlich)",
}

FORECAST_START_TIMES = (
    datetime(2026, 12, 22, 0, tzinfo=UTC),
    datetime(2026, 12, 22, 12, tzinfo=UTC),
    datetime(2026, 12, 23, 0, tzinfo=UTC),
    datetime(2026, 12, 23, 12, tzinfo=UTC),
    datetime(2026, 12, 24, 0, tzinfo=UTC),
    datetime(2026, 12, 24, 12, tzinfo=UTC),
)

LEVEL_VALUES = {
    0: ("positiver Einfluss", "#006eff"),
    1: ("kein Einfluss", "#37ba29"),
    2: ("geringe Gefährdung", "#ffff00"),
}

SNAPSHOT_CASES = (
    {
        "ident": 2,
        "data_valid": True,
        "cell_id": 2,
        "cell_name": "Mecklenburg-Vorpommern",
        "last_update": datetime(2026, 12, 23, 7, 39, 33, 961000, tzinfo=UTC),
        "forecast_levels": {
            1: [2, 1, 1, 2, 0, 1],
            2: [2, 1, 2, 2, 1, 1],
            3: [1, 1, 1, 2, 1, 1],
            4: [1, 1, 2, 2, 2, 1],
            5: [2, 1, 2, 2, 2, 1],
            6: [1, 1, 1, 2, 1, 1],
        },
    },
    {
        "ident": 7,
        "data_valid": True,
        "cell_id": 7,
        "cell_name": "Hessen, Rheinland-Pfalz, Saarland",
        "last_update": datetime(2026, 12, 23, 7, 39, 39, 35000, tzinfo=UTC),
        "forecast_levels": {
            1: [1, 1, 1, 2, 2, 1],
            2: [1, 1, 2, 1, 2, 1],
            3: [1, 1, 1, 2, 2, 1],
            4: [1, 1, 2, 1, 2, 1],
            5: [1, 1, 2, 1, 2, 1],
            6: [1, 1, 1, 2, 2, 1],
        },
    },
    {
        "ident": "Östliches und südliches Niedersachsen",
        "data_valid": True,
        "cell_id": 4,
        "cell_name": "Östliches und südliches Niedersachsen",
        "last_update": datetime(2026, 12, 23, 7, 39, 44, 167000, tzinfo=UTC),
        "forecast_levels": {
            1: [1, 1, 1, 2, 2, 1],
            2: [1, 1, 2, 1, 2, 1],
            3: [1, 1, 1, 2, 2, 1],
            4: [1, 1, 2, 1, 2, 1],
            5: [1, 1, 2, 1, 2, 1],
            6: [1, 1, 1, 2, 2, 1],
        },
    },
    {
        "ident": "Schwaben, Oberbayern",
        "data_valid": True,
        "cell_id": 11,
        "cell_name": "Schwaben, Oberbayern",
        "last_update": datetime(2026, 12, 23, 7, 39, 46, 951000, tzinfo=UTC),
        "forecast_levels": {
            1: [2, 1, 1, 1, 2, 2],
            2: [2, 1, 2, 2, 2, 2],
            3: [1, 1, 1, 1, 2, 2],
            4: [2, 1, 2, 2, 2, 2],
            5: [2, 1, 2, 2, 2, 2],
            6: [1, 1, 1, 1, 2, 2],
        },
    },
    {
        "ident": 12,
        "data_valid": False,
        "cell_id": None,
        "cell_name": None,
        "last_update": None,
        "forecast_levels": None,
    },
    {
        "ident": "Hintertupfing",
        "data_valid": False,
        "cell_id": None,
        "cell_name": None,
        "last_update": None,
        "forecast_levels": None,
    },
)


def build_forecast_data(forecast_levels):
    """Build the complete public forecast dictionary."""
    forecast_data = {}
    for forecast_id, levels in forecast_levels.items():
        forecast_data[forecast_id] = {
            "name": FORECAST_NAMES[forecast_id],
            "forecast": [],
        }
        for start_time, level in zip(FORECAST_START_TIMES, levels):
            impact, color = LEVEL_VALUES[level]
            forecast_data[forecast_id]["forecast"].append(
                {
                    "start_time": start_time,
                    "level": level,
                    "impact": impact,
                    "color": color,
                }
            )
    return forecast_data


@pytest.mark.parametrize("expected", SNAPSHOT_CASES)
def test_bioweather_snapshot(monkeypatch, expected):
    """Parse every public field using a captured DWD response."""
    install_snapshot_get(monkeypatch)

    api = DwdBioWeatherAPI(identifier=expected["ident"])

    assert bool(api) == expected["data_valid"]
    assert api.data_valid == expected["data_valid"]
    assert api.cell_id == expected["cell_id"]
    assert api.cell_name == expected["cell_name"]
    assert api.last_update == expected["last_update"]
    assert api.forecast_data == (
        build_forecast_data(expected["forecast_levels"])
        if expected["forecast_levels"] is not None
        else None
    )

    if expected["data_valid"]:
        assert len(api) == 36
        assert str(api) == "Highest forecasted impact level: 2"
    else:
        assert len(api) == 0
        assert str(api) == "No valid data available"


def test_bioweather_custom_timeout(monkeypatch):
    """Use the custom timeout for initialization and update requests."""
    timeouts = []
    install_snapshot_get(monkeypatch, timeouts)

    api = DwdBioWeatherAPI(identifier=2, timeout=20.0)
    api.update()

    assert timeouts
    assert set(timeouts) == {20.0}


def test_bioweather_initial_update_can_be_disabled(monkeypatch):
    """The initial update can be disabled explicitly."""
    monkeypatch.setattr(
        "dwdwfsapi.bioweather.query_dwd",
        lambda **kwargs: pytest.fail("initial update must not run"),
    )

    api = DwdBioWeatherAPI(identifier=2, perform_initial_update=False)

    assert api.data_valid is False


@pytest.mark.parametrize(
    "response",
    [
        {},
        {"numberReturned": 1, "features": []},
        {"numberReturned": 1, "features": [{"properties": None}]},
        {"numberReturned": 1, "features": [{"properties": {"GF": 2}}]},
        {"numberReturned": 2, "features": [{"properties": {"GF": 2, "GEN": None}}]},
    ],
)
def test_bioweather_malformed_region_response(monkeypatch, caplog, response):
    """Log malformed region responses and keep the API in its initial state."""
    monkeypatch.setattr("dwdwfsapi.bioweather.query_dwd", lambda **kwargs: response)
    caplog.set_level("DEBUG", logger="dwdwfsapi")

    api = DwdBioWeatherAPI(identifier=2)

    assert api.data_valid is False
    assert api.cell_id is None
    assert api.cell_name is None
    assert api.last_update is None
    assert api.forecast_data is None
    assert "Failed to parse bioweather region response" in caplog.text


def test_bioweather_retries_after_malformed_region_response(monkeypatch):
    """A later update can resolve the region after a malformed response."""
    with monkeypatch.context() as patch:
        patch.setattr("dwdwfsapi.bioweather.query_dwd", lambda **kwargs: {})
        api = DwdBioWeatherAPI(identifier=2)

    assert api.data_valid is False
    install_snapshot_get(monkeypatch)
    api.update()

    assert api.data_valid is True
    assert api.cell_id == 2
