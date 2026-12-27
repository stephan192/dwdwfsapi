"""Tests for dwdwfsapi bioweather module."""

from datetime import UTC, datetime, timedelta

import pytest

from dwdwfsapi import DwdBioWeatherAPI

pytestmark = pytest.mark.live

MIN_LEVEL = 0  # 0 = positive impact
MAX_LEVEL = 3  # 3 = high risk
TIME_TOLERANCE = 15  # seconds
FORECAST_TYPES = 6  # Number of different forecast types
FORECAST_COUNT = 6  # Number forecasts per type

TESTCASES = (
    (2, 2, "Mecklenburg-Vorpommern"),
    (7, 7, "Hessen, Rheinland-Pfalz, Saarland"),
    (
        "Östliches und südliches Niedersachsen",
        4,
        "Östliches und südliches Niedersachsen",
    ),
    ("Schwaben, Oberbayern", 11, "Schwaben, Oberbayern"),
    (12, None, None),
    ("Hintertupfing", None, None),
)


@pytest.mark.parametrize(
    "identifier, expected_id, expected_name",
    TESTCASES,
)
def test_bioweather(identifier, expected_id, expected_name):
    """Test a valid or invalid bioweather identifier."""
    start_time = datetime.now(UTC) - timedelta(seconds=TIME_TOLERANCE)
    stop_time = datetime.now(UTC) + timedelta(seconds=TIME_TOLERANCE)
    dwd = DwdBioWeatherAPI(identifier=identifier)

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
