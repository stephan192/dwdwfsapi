"""Deterministic bioweather parser tests using captured DWD responses."""

from datetime import UTC, datetime

import pytest

from dwdwfsapi import DwdBioWeatherAPI
from dwdwfsapi.bioweather import convert_forecast_data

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


@pytest.mark.parametrize(
    ("data", "expected", "message", "error_type"),
    [
        (
            {
                "FORECAST_DATE": "2026-12-22",
                "BIOWETTERINT": 0,
                "PARAMETER_VALUE": "no influence",
                "EC_AREA_COLOR": "invalid",
            },
            {
                "start_time": datetime(2026, 12, 22),
                "level": 0,
                "impact": "no influence",
                "color": "#000000",
            },
            "Failed to parse forecast color",
            "ValueError",
        ),
        ({}, None, "Failed to convert forecast data", "KeyError"),
    ],
)
def test_invalid_bioweather_forecast_data_logs_without_traceback(
    caplog, data, expected, message, error_type
):
    """Keep forecast fallbacks and log parsing failures."""
    caplog.set_level("DEBUG", logger="dwdwfsapi")

    result = convert_forecast_data(data)

    assert result == expected
    record = caplog.records[0]
    assert record.getMessage().startswith(
        f"{message} [{error_type}] (bioweather.py line "
    )
    assert record.exc_info is None


def test_invalid_bioweather_timestamp_falls_back_and_logs(monkeypatch, caplog):
    """Keep the timestamp fallback and log the parsing failure."""

    def query_dwd(**kwargs):
        if "Biowettergebiete" in kwargs["typeName"]:
            return {
                "numberReturned": 1,
                "features": [{"properties": {"GF": 2, "GEN": "Test"}}],
            }
        return {"timeStamp": "invalid", "numberReturned": 0}

    monkeypatch.setattr("dwdwfsapi.bioweather.query_dwd", query_dwd)
    caplog.set_level("DEBUG", logger="dwdwfsapi")
    before = datetime.now(UTC)

    api = DwdBioWeatherAPI(identifier=2)

    assert api.data_valid is True
    assert before <= api.last_update <= datetime.now(UTC)
    assert "Failed to parse forecast timestamp" in caplog.text


@pytest.mark.parametrize(
    "forecast_response",
    [
        {
            "timeStamp": None,
            "numberReturned": 1,
            "features": [{"properties": {}}],
        },
        {
            "timeStamp": None,
            "numberReturned": 1,
            "features": [{"properties": {"EC_II": 1}}],
        },
    ],
)
def test_bioweather_invalid_forecast_response(monkeypatch, caplog, forecast_response):
    """Keep the API invalid and log malformed forecast responses."""

    def query_dwd(**kwargs):
        if "Biowettergebiete" in kwargs["typeName"]:
            return {
                "numberReturned": 1,
                "features": [{"properties": {"GF": 2, "GEN": "Test"}}],
            }
        return forecast_response

    monkeypatch.setattr("dwdwfsapi.bioweather.query_dwd", query_dwd)
    caplog.set_level("DEBUG", logger="dwdwfsapi")

    api = DwdBioWeatherAPI(identifier=2)

    assert api.data_valid is False
    assert api.last_update is None
    assert api.forecast_data is None
    assert "Failed to parse forecast response" in caplog.text


@pytest.mark.parametrize(
    "response",
    [
        None,
        {},
        {"numberReturned": 1, "features": []},
        {"numberReturned": 1, "features": [{"properties": None}]},
        {"numberReturned": 1, "features": [{"properties": {"GF": 2}}]},
        {"numberReturned": 2, "features": [{"properties": {"GF": 2, "GEN": None}}]},
    ],
)
def test_bioweather_invalid_region_response(monkeypatch, caplog, response):
    """Keep the API invalid after unavailable or malformed region responses."""
    queries = []

    def query_dwd(**kwargs):
        queries.append(kwargs)
        return response

    monkeypatch.setattr("dwdwfsapi.bioweather.query_dwd", query_dwd)
    caplog.set_level("DEBUG", logger="dwdwfsapi")

    api = DwdBioWeatherAPI(identifier=2)

    assert api.data_valid is False
    assert api.cell_id is None
    assert api.cell_name is None
    assert api.last_update is None
    assert api.forecast_data is None
    assert len(queries) == 1
    if response is None:
        assert not caplog.records
    else:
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
