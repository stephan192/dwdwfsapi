"""Tests for dwdwfsapi weatherwarnings module."""

from datetime import UTC, datetime, timedelta

import pytest

from dwdwfsapi import DwdWeatherWarningsAPI

pytestmark = pytest.mark.live

MIN_WARNING_LEVEL = 0  # 0 = no warning
MAX_WARNING_LEVEL = 4  # 4 = extreme weather
TIME_TOLERANCE = 15  # seconds

TESTCASES = (
    (808436003, 808436003, "Gemeinde Aichstetten"),
    (106439000, 106439000, "Rheingau-Taunus-Kreis"),
    (209903000, 209903000, "Forggensee"),
    (501000002, 501000002, "Helgoland"),
    ("Gemeinde Olching", 809179142, "Gemeinde Olching"),
    ("Kreis Stade", 103359000, "Kreis Stade"),
    ("Wörthsee", 209906000, "Wörthsee"),
    ("Östlich Rügen", 501000008, "Östlich Rügen"),
    (
        (53.34108422289897, 7.1901377643426745),
        803402000,
        "Stadt Emden",
    ),
    (
        (51.34854410136008, 12.371143867332414),
        714713005,
        "Leipzig-Mitte",
    ),
    (12345678, None, None),
    ("Hintertupfing", None, None),
    ((0.0, 0.0), None, None),
)


@pytest.mark.parametrize(
    "identifier, expected_id, expected_name",
    TESTCASES,
)
def test_weatherwarnings(identifier, expected_id, expected_name):
    """Test a valid or invalid weather-warning identifier."""
    start_time = datetime.now(UTC) - timedelta(seconds=TIME_TOLERANCE)
    stop_time = datetime.now(UTC) + timedelta(seconds=TIME_TOLERANCE)
    dwd = DwdWeatherWarningsAPI(identifier=identifier)

    if expected_id is None:
        assert not dwd.data_valid
        assert dwd.warncell_id is None
        assert dwd.warncell_name is None
        assert dwd.last_update is None
        assert dwd.current_warning_level is None
        assert dwd.expected_warning_level is None
        assert dwd.current_warnings is None
        assert dwd.expected_warnings is None
    else:
        assert dwd.data_valid
        assert dwd.warncell_id == expected_id
        assert dwd.warncell_name == expected_name
        assert start_time < dwd.last_update < stop_time
        assert MIN_WARNING_LEVEL <= dwd.current_warning_level <= MAX_WARNING_LEVEL
        assert MIN_WARNING_LEVEL <= dwd.expected_warning_level <= MAX_WARNING_LEVEL
        assert isinstance(dwd.current_warnings, list)
        assert isinstance(dwd.expected_warnings, list)
