"""Tests for dwdwfsapi pollenflight module."""

from datetime import UTC, datetime, timedelta

import pytest

from dwdwfsapi import DwdPollenFlightAPI

pytestmark = pytest.mark.live

MIN_LEVEL = 0  # 0 = none
MAX_LEVEL = 6  # 3 = high
TIME_TOLERANCE = 15  # seconds
FORECAST_TYPES = 8  # Number of different forecast types
FORECAST_COUNT = 3  # Number forecasts per type

TESTCASES = (
    (11, 11, "Inseln und Marschen"),
    (62, 62, "Harz"),
    (122, 122, "Donauniederungen"),
    ("Mecklenburg-Vorpommern", 20, "Mecklenburg-Vorpommern"),
    ("Rhein-Main", 92, "Rhein-Main"),
    (
        "Hohenlohe/mittlerer Neckar/Oberschwaben",
        112,
        "Hohenlohe/mittlerer Neckar/Oberschwaben",
    ),
    (130, None, None),
    ("Hintertupfing", None, None),
)


@pytest.mark.parametrize(
    "identifier, expected_id, expected_name",
    TESTCASES,
)
def test_pollenflight(identifier, expected_id, expected_name):
    """Test a valid or invalid pollenflight identifier."""
    start_time = datetime.now(UTC) - timedelta(seconds=TIME_TOLERANCE)
    stop_time = datetime.now(UTC) + timedelta(seconds=TIME_TOLERANCE)
    dwd = DwdPollenFlightAPI(identifier=identifier)

    if expected_id is None:
        assert not dwd.data_valid
        assert dwd.cell_id is None
        assert dwd.cell_name is None
        assert dwd.last_update is None
        assert dwd.forecast_data is None
    else:
        assert dwd.data_valid
        assert dwd.cell_id == expected_id
        assert dwd.cell_name == expected_name
        assert start_time < dwd.last_update < stop_time
        assert isinstance(dwd.forecast_data, dict)
        assert len(dwd.forecast_data) == FORECAST_TYPES
        for value in dwd.forecast_data.values():
            assert len(value["forecast"]) == FORECAST_COUNT
            for entry in value["forecast"]:
                assert MIN_LEVEL <= entry["level"] <= MAX_LEVEL
