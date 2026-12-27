"""Deterministic pollenflight parser tests using captured DWD responses."""

from datetime import UTC, datetime

import pytest

from dwdwfsapi import DwdPollenFlightAPI

# pylint: disable-next=relative-beyond-top-level
from .snapshot_urls import install_snapshot_get

FORECAST_NAMES = {
    1: "Hasel",
    2: "Erle",
    3: "Birke",
    4: "Gräser",
    5: "Roggen",
    6: "Beifuß",
    7: "Ambrosia",
    8: "Esche",
}

FORECAST_START_TIMES = (
    datetime(2026, 12, 22, 0, tzinfo=UTC),
    datetime(2026, 12, 23, 0, tzinfo=UTC),
    datetime(2026, 12, 24, 0, tzinfo=UTC),
)

SNAPSHOT_CASES = (
    {
        "ident": 11,
        "data_valid": True,
        "cell_id": 11,
        "cell_name": "Inseln und Marschen",
        "last_update": datetime(2026, 12, 23, 7, 39, 50, 169000, tzinfo=UTC),
        "forecast_ids": (1, 2, 8, 3, 4, 5, 6, 7),
    },
    {
        "ident": 62,
        "data_valid": True,
        "cell_id": 62,
        "cell_name": "Harz",
        "last_update": datetime(2026, 12, 23, 7, 39, 52, 311000, tzinfo=UTC),
        "forecast_ids": (3, 4, 5, 6, 7, 1, 2, 8),
    },
    {
        "ident": 122,
        "data_valid": True,
        "cell_id": 122,
        "cell_name": "Donauniederungen",
        "last_update": datetime(2026, 12, 23, 7, 39, 53, 966000, tzinfo=UTC),
        "forecast_ids": (1, 2, 8, 3, 4, 5, 6, 7),
    },
    {
        "ident": "Mecklenburg-Vorpommern",
        "data_valid": True,
        "cell_id": 20,
        "cell_name": "Mecklenburg-Vorpommern",
        "last_update": datetime(2026, 12, 23, 7, 39, 56, 361000, tzinfo=UTC),
        "forecast_ids": (1, 2, 8, 3, 4, 5, 6, 7),
    },
    {
        "ident": "Rhein-Main",
        "data_valid": True,
        "cell_id": 92,
        "cell_name": "Rhein-Main",
        "last_update": datetime(2026, 12, 23, 7, 39, 57, 773000, tzinfo=UTC),
        "forecast_ids": (1, 2, 8, 3, 4, 5, 6, 7),
    },
    {
        "ident": "Hohenlohe/mittlerer Neckar/Oberschwaben",
        "data_valid": True,
        "cell_id": 112,
        "cell_name": "Hohenlohe/mittlerer Neckar/Oberschwaben",
        "last_update": datetime(2026, 12, 23, 7, 39, 59, 32000, tzinfo=UTC),
        "forecast_ids": (1, 2, 8, 3, 4, 5, 6, 7),
    },
    {
        "ident": 130,
        "data_valid": False,
        "cell_id": None,
        "cell_name": None,
        "last_update": None,
        "forecast_ids": None,
    },
    {
        "ident": "Hintertupfing",
        "data_valid": False,
        "cell_id": None,
        "cell_name": None,
        "last_update": None,
        "forecast_ids": None,
    },
)


def build_forecast_data(forecast_ids):
    """Build the complete public pollenflight forecast dictionary."""
    forecast_data = {}
    for forecast_id in forecast_ids:
        forecast_data[forecast_id] = {
            "name": FORECAST_NAMES[forecast_id],
            "forecast": [
                {
                    "start_time": start_time,
                    "level": 0,
                    "impact": "keine",
                    "color": "#ffffff",
                }
                for start_time in FORECAST_START_TIMES
            ],
        }
    return forecast_data


@pytest.mark.parametrize("expected", SNAPSHOT_CASES)
def test_pollenflight_snapshot(monkeypatch, expected):
    """Parse every public field using a captured DWD response."""
    install_snapshot_get(monkeypatch)

    api = DwdPollenFlightAPI(identifier=expected["ident"])

    assert bool(api) == expected["data_valid"]
    assert api.data_valid == expected["data_valid"]
    assert api.cell_id == expected["cell_id"]
    assert api.cell_name == expected["cell_name"]
    assert api.last_update == expected["last_update"]
    assert api.forecast_data == (
        build_forecast_data(expected["forecast_ids"])
        if expected["forecast_ids"] is not None
        else None
    )

    if expected["data_valid"]:
        assert len(api) == 24
        assert str(api) == "Highest forecasted impact level: 0"
    else:
        assert len(api) == 0
        assert str(api) == "No valid data available"


def test_pollenflight_custom_timeout(monkeypatch):
    """Use the custom timeout for initialization and update requests."""
    timeouts = []
    install_snapshot_get(monkeypatch, timeouts)

    api = DwdPollenFlightAPI(identifier=11, timeout=30.0)
    api.update()

    assert timeouts
    assert set(timeouts) == {30.0}


def test_pollenflight_initial_update_can_be_disabled(monkeypatch):
    """The initial update can be disabled explicitly."""
    monkeypatch.setattr(
        "dwdwfsapi.pollenflight.query_dwd",
        lambda **kwargs: pytest.fail("initial update must not run"),
    )

    api = DwdPollenFlightAPI(identifier=11, perform_initial_update=False)

    assert api.data_valid is False


@pytest.mark.parametrize(
    "response",
    [
        {},
        {"numberReturned": 1, "features": []},
        {"numberReturned": 1, "features": [{"properties": None}]},
        {"numberReturned": 1, "features": [{"properties": {"GF": 11}}]},
        {
            "numberReturned": 2,
            "features": [{"properties": {"GF": 11, "GEN": "Test"}}, {}],
        },
    ],
)
def test_pollenflight_malformed_region_response(monkeypatch, caplog, response):
    """Log malformed region responses and keep the API in its initial state."""
    monkeypatch.setattr("dwdwfsapi.pollenflight.query_dwd", lambda **kwargs: response)
    caplog.set_level("DEBUG", logger="dwdwfsapi")

    api = DwdPollenFlightAPI(identifier=11)

    assert api.data_valid is False
    assert api.cell_id is None
    assert api.cell_name is None
    assert api.last_update is None
    assert api.forecast_data is None
    assert "Failed to parse pollenflight region response" in caplog.text


def test_pollenflight_retries_after_malformed_region_response(monkeypatch):
    """A later update can resolve the region after a malformed response."""
    with monkeypatch.context() as patch:
        patch.setattr("dwdwfsapi.pollenflight.query_dwd", lambda **kwargs: {})
        api = DwdPollenFlightAPI(identifier=11)

    install_snapshot_get(monkeypatch)
    api.update()

    assert api.data_valid is True
    assert api.cell_id == 11
