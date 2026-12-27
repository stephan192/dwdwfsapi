"""Deterministic weather-warning parser tests using captured DWD responses."""

from datetime import UTC, datetime

import pytest

from dwdwfsapi import DwdWeatherWarningsAPI

# pylint: disable-next=relative-beyond-top-level
from .snapshot_urls import install_snapshot_get

SNAPSHOT_CASES = (
    {
        "ident": 808436003,
        "data_valid": True,
        "warncell_id": 808436003,
        "warncell_name": "Gemeinde Aichstetten",
        "last_update": datetime(2026, 12, 23, 7, 39, 59, 874000, tzinfo=UTC),
        "current_level": 0,
        "expected_level": 0,
        "current": [],
        "expected": [],
    },
    {
        "ident": 106439000,
        "data_valid": True,
        "warncell_id": 106439000,
        "warncell_name": "Rheingau-Taunus-Kreis",
        "last_update": datetime(2026, 12, 23, 7, 40, 6, 505000, tzinfo=UTC),
        "current_level": 0,
        "expected_level": 0,
        "current": [],
        "expected": [],
    },
    {
        "ident": 209903000,
        "data_valid": True,
        "warncell_id": 209903000,
        "warncell_name": "Forggensee",
        "last_update": datetime(2026, 12, 23, 7, 28, 10, 10000, tzinfo=UTC),
        "current_level": 0,
        "expected_level": 0,
        "current": [],
        "expected": [],
    },
    {
        "ident": 501000002,
        "data_valid": True,
        "warncell_id": 501000002,
        "warncell_name": "Helgoland",
        "last_update": datetime(2026, 12, 23, 7, 28, 10, 417000, tzinfo=UTC),
        "current_level": 1,
        "expected_level": 0,
        "current": [
            {
                "start_time": datetime(2026, 12, 23, 4, 16, tzinfo=UTC),
                "end_time": None,
                "event": "STARKWIND",
                "event_code": 11,
                "headline": (
                    "Amtliche Warnung des Seewetterdienstes Hamburg " "vor STARKWIND"
                ),
                "description": "Südwest 6, dabei Böen von 8 Beaufort.",
                "instruction": None,
                "urgency": "immediate",
                "level": 1,
                "parameters": None,
                "color": "#ffeb3b",
            }
        ],
        "expected": [],
    },
    {
        "ident": "Gemeinde Olching",
        "data_valid": True,
        "warncell_id": 809179142,
        "warncell_name": "Gemeinde Olching",
        "last_update": datetime(2026, 12, 23, 7, 40, 1, 169000, tzinfo=UTC),
        "current_level": 0,
        "expected_level": 0,
        "current": [],
        "expected": [],
    },
    {
        "ident": "Kreis Stade",
        "data_valid": True,
        "warncell_id": 103359000,
        "warncell_name": "Kreis Stade",
        "last_update": datetime(2026, 12, 23, 7, 40, 11, 849000, tzinfo=UTC),
        "current_level": 0,
        "expected_level": 0,
        "current": [],
        "expected": [],
    },
    {
        "ident": "Wörthsee",
        "data_valid": True,
        "warncell_id": 209906000,
        "warncell_name": "Wörthsee",
        "last_update": datetime(2026, 12, 23, 7, 28, 10, 233000, tzinfo=UTC),
        "current_level": 0,
        "expected_level": 0,
        "current": [],
        "expected": [],
    },
    {
        "ident": "Östlich Rügen",
        "data_valid": True,
        "warncell_id": 501000008,
        "warncell_name": "Östlich Rügen",
        "last_update": datetime(2026, 12, 23, 7, 28, 10, 613000, tzinfo=UTC),
        "current_level": 0,
        "expected_level": 0,
        "current": [],
        "expected": [],
    },
    {
        "ident": (53.34108422289897, 7.1901377643426745),
        "data_valid": True,
        "warncell_id": 803402000,
        "warncell_name": "Stadt Emden",
        "last_update": datetime(2026, 12, 23, 7, 28, 10, 815000, tzinfo=UTC),
        "current_level": 0,
        "expected_level": 0,
        "current": [],
        "expected": [],
    },
    {
        "ident": (51.34854410136008, 12.371143867332414),
        "data_valid": True,
        "warncell_id": 714713005,
        "warncell_name": "Leipzig-Mitte",
        "last_update": datetime(2026, 12, 23, 7, 28, 11, 22000, tzinfo=UTC),
        "current_level": 1,
        "expected_level": 0,
        "current": [
            {
                "start_time": datetime(2026, 12, 22, 19, 0, tzinfo=UTC),
                "end_time": datetime(2026, 12, 23, 9, 0, tzinfo=UTC),
                "event": "FROST",
                "event_code": 22,
                "headline": "Amtliche WARNUNG vor FROST",
                "description": (
                    "Vor allem bei Aufklaren tritt leichter Frost " "um -1 °C auf."
                ),
                "instruction": (
                    "Hinweis auf: mögliche Frostschäden. \n"
                    "Handlungsempfehlungen: \n"
                    "ggf. Frostschutzmaßnahmen ergreifen"
                ),
                "urgency": "immediate",
                "level": 1,
                "parameters": {
                    "occurrence": "particularly as the sky clears",
                    "minimum temperature": "~-1 [°C]",
                },
                "color": "#ffeb3b",
            },
            {
                "start_time": datetime(2026, 12, 23, 5, 1, tzinfo=UTC),
                "end_time": datetime(2026, 12, 23, 9, 0, tzinfo=UTC),
                "event": "GLÄTTE",
                "event_code": 84,
                "headline": "Amtliche WARNUNG vor GLÄTTE",
                "description": "Es besteht vereinzelt Glättegefahr.",
                "instruction": (
                    "Hinweis auf: Rutschgefahr. \n"
                    "Handlungsempfehlungen: \n"
                    "Verhalten im Straßenverkehr anpassen"
                ),
                "urgency": "immediate",
                "level": 1,
                "parameters": {"occurrence": "isolated"},
                "color": "#ffeb3b",
            },
            {
                "start_time": datetime(2026, 12, 23, 0, 25, tzinfo=UTC),
                "end_time": datetime(2026, 12, 23, 8, 0, tzinfo=UTC),
                "event": "NEBEL",
                "event_code": 59,
                "headline": "Amtliche WARNUNG vor NEBEL",
                "description": "Es tritt zeitweise Nebel mit Sichtweiten unter 150 Metern auf.",
                "instruction": (
                    "Hinweis auf: mögliche starke Sichteinschränkungen. \n"
                    "Handlungsempfehlungen: \n"
                    "Fahrverhalten an plötzlich auftretende "
                    "Sichtbehinderungen (Nebelbänke) anpassen"
                ),
                "urgency": "immediate",
                "level": 1,
                "parameters": {"visibility": "<150 [m]"},
                "color": "#ffeb3b",
            },
        ],
        "expected": [],
    },
    {
        "ident": 12345678,
        "data_valid": False,
        "warncell_id": None,
        "warncell_name": None,
        "last_update": None,
        "current_level": None,
        "expected_level": None,
        "current": None,
        "expected": None,
    },
    {
        "ident": "Hintertupfing",
        "data_valid": False,
        "warncell_id": None,
        "warncell_name": None,
        "last_update": None,
        "current_level": None,
        "expected_level": None,
        "current": None,
        "expected": None,
    },
    {
        "ident": (0.0, 0.0),
        "data_valid": False,
        "warncell_id": None,
        "warncell_name": None,
        "last_update": None,
        "current_level": None,
        "expected_level": None,
        "current": None,
        "expected": None,
    },
)


@pytest.mark.parametrize("expected", SNAPSHOT_CASES)
def test_weatherwarnings_snapshot(monkeypatch, expected):
    """Parse every public field using captured DWD responses."""
    install_snapshot_get(monkeypatch)

    api = DwdWeatherWarningsAPI(identifier=expected["ident"])

    assert bool(api) == expected["data_valid"]
    assert api.data_valid == expected["data_valid"]
    assert api.warncell_id == expected["warncell_id"]
    assert api.warncell_name == expected["warncell_name"]
    assert api.last_update == expected["last_update"]
    assert api.current_warning_level == expected["current_level"]
    assert api.expected_warning_level == expected["expected_level"]
    assert api.current_warnings == expected["current"]
    assert api.expected_warnings == expected["expected"]

    if expected["data_valid"]:
        assert len(api) == (len(expected["current"]) + len(expected["expected"]))
        assert str(api) == (
            f"{len(expected['current'])} current and"
            f" {len(expected['expected'])} expected warnings"
            f" issued by DWD for '{expected['warncell_name']}'"
        )
    else:
        assert len(api) == 0
        assert str(api) == "No valid data available"


def test_weatherwarnings_custom_timeout(monkeypatch):
    """Use the custom timeout for initialization and update requests."""
    timeouts = []
    install_snapshot_get(monkeypatch, timeouts)

    api = DwdWeatherWarningsAPI(identifier=106439000, timeout=40.0)
    api.update()

    assert timeouts
    assert set(timeouts) == {40.0}


def test_weatherwarnings_initial_update_can_be_disabled(monkeypatch):
    """The initial update can be disabled explicitly."""
    monkeypatch.setattr(
        "dwdwfsapi.weatherwarnings.query_dwd",
        lambda **kwargs: pytest.fail("initial update must not run"),
    )

    api = DwdWeatherWarningsAPI(identifier=106439000, perform_initial_update=False)

    assert api.data_valid is False


@pytest.mark.parametrize(
    "response",
    [
        {},
        {"numberReturned": 1, "features": []},
        {"numberReturned": 1, "features": [{"properties": None}]},
        {"numberReturned": 1, "features": [{"properties": {"WARNCELLID": 106439000}}]},
        {
            "numberReturned": 2,
            "features": [{"properties": {"WARNCELLID": 106439000, "NAME": None}}],
        },
    ],
)
def test_weatherwarnings_malformed_region_response(monkeypatch, caplog, response):
    """Log malformed region responses and keep the API in its initial state."""
    monkeypatch.setattr(
        "dwdwfsapi.weatherwarnings.query_dwd", lambda **kwargs: response
    )
    caplog.set_level("DEBUG", logger="dwdwfsapi")

    api = DwdWeatherWarningsAPI(identifier=106439000)

    assert api.data_valid is False
    assert api.warncell_id is None
    assert api.warncell_name is None
    assert api.last_update is None
    assert api.current_warning_level is None
    assert api.current_warnings is None
    assert api.expected_warning_level is None
    assert api.expected_warnings is None
    assert "Failed to parse weather warnings region response" in caplog.text


def test_weatherwarnings_retries_after_malformed_region_response(monkeypatch):
    """A later update can resolve the region after a malformed response."""
    with monkeypatch.context() as patch:
        patch.setattr("dwdwfsapi.weatherwarnings.query_dwd", lambda **kwargs: {})
        api = DwdWeatherWarningsAPI(identifier=106439000)

    assert api.data_valid is False
    install_snapshot_get(monkeypatch)
    api.update()

    assert api.data_valid is True
    assert api.warncell_id == 106439000


def test_weatherwarnings_searches_next_region_after_malformed_response(monkeypatch):
    """Continue searching other regions after a malformed region response."""
    queries = []

    def query_dwd(**kwargs):
        queries.append(kwargs)
        if kwargs["typeName"] == "dwd:Warngebiete_Gemeinden":
            return {
                "numberReturned": 1,
                "features": [{"properties": {"WARNCELLID": 1}}],
            }
        if kwargs["typeName"] == "dwd:Warngebiete_Kreise":
            return {
                "numberReturned": 1,
                "features": [{"properties": {"WARNCELLID": 106439000, "NAME": "Test"}}],
            }
        if kwargs["typeName"] == "dwd:Warnungen_Landkreise":
            return {"numberReturned": 0, "timeStamp": None}
        raise AssertionError(f"Unexpected query: {kwargs}")

    monkeypatch.setattr("dwdwfsapi.weatherwarnings.query_dwd", query_dwd)

    api = DwdWeatherWarningsAPI(identifier=106439000)

    assert api.data_valid is True
    assert api.warncell_id == 106439000
    assert api.warncell_name == "Test"
    assert [query["typeName"] for query in queries] == [
        "dwd:Warngebiete_Gemeinden",
        "dwd:Warngebiete_Kreise",
        "dwd:Warnungen_Landkreise",
    ]
    assert queries[-1]["CQL_FILTER"] == "GC_WARNCELLID='106439000'"
