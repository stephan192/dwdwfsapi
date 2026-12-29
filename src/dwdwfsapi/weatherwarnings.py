"""Python client to retrieve weather warnings from DWD."""

from datetime import UTC, datetime
from typing import Any

from .core import (
    DEFAULT_TIMEOUT,
    fetch_json,
    log_exception,
    normalize_timeout,
    query_dwd,
)


def get_all_weatherwarning_cells(
    timeout: float = DEFAULT_TIMEOUT,
) -> dict[str, str] | None:
    """Return all available weather warning cells using a timeout in seconds."""
    return fetch_json(
        "https://raw.githubusercontent.com/stephan192/dwdwfsapi/refs/heads/master/docs/"
        + "warncells.json",
        timeout=normalize_timeout(timeout),
    )


def convert_warning_data(data_in: dict[str, Any]) -> dict[str, Any]:
    """Convert the data received from DWD."""
    # pylint: disable=too-many-branches
    # pylint: disable=too-many-statements

    weather_severity_mapping = {
        "minor": 1,
        "moderate": 2,
        "severe": 3,
        "extreme": 4,
    }

    # Make all keys lowercase
    data_in = {k.lower(): v for k, v in data_in.items()}

    # Default init
    data_out = {
        "start_time": None,
        "end_time": None,
        "event": None,
        "event_code": 0,
        "headline": None,
        "description": None,
        "instruction": None,
        "urgency": "immediate",
        "level": 0,
        "parameters": None,
        "color": "#000000",
    }

    # Convert data
    if "onset" in data_in:
        try:
            data_out["start_time"] = datetime.fromisoformat(data_in["onset"])
        except Exception as err:  # pylint: disable=broad-exception-caught
            log_exception("Failed to parse warning onset", err)
            data_out["start_time"] = None
    if "expires" in data_in:
        try:
            data_out["end_time"] = datetime.fromisoformat(data_in["expires"])
        except Exception as err:  # pylint: disable=broad-exception-caught
            log_exception("Failed to parse warning expiration", err)
            data_out["end_time"] = None
    if "event" in data_in:
        data_out["event"] = data_in["event"]
    if "ec_ii" in data_in:
        try:
            data_out["event_code"] = int(data_in["ec_ii"])
        except Exception as err:  # pylint: disable=broad-exception-caught
            log_exception("Failed to parse warning event code", err)
            data_out["event_code"] = 0
    if "headline" in data_in:
        data_out["headline"] = data_in["headline"]
    if "description" in data_in:
        data_out["description"] = data_in["description"]
    if "instruction" in data_in:
        data_out["instruction"] = data_in["instruction"]
    if "urgency" in data_in:
        if data_in["urgency"].lower() == "future":
            data_out["urgency"] = "future"
        else:
            data_out["urgency"] = "immediate"
    if "severity" in data_in:
        try:
            if data_in["severity"].lower() in weather_severity_mapping:
                data_out["level"] = weather_severity_mapping[
                    data_in["severity"].lower()
                ]
        except Exception as err:  # pylint: disable=broad-exception-caught
            log_exception("Failed to parse warning severity", err)
            data_out["level"] = 0
    if "parametername" in data_in and "parametervalue" in data_in:
        # Depending on the query the keys and values are either seperated
        # by , or ;
        try:
            if "," in data_in["parametername"]:
                keys = data_in["parametername"].split(",")
                values = data_in["parametervalue"].split(",")
            else:
                keys = data_in["parametername"].split(";")
                values = data_in["parametervalue"].split(";")
            data_out["parameters"] = dict(zip(keys, values))
        except Exception as err:  # pylint: disable=broad-exception-caught
            log_exception("Failed to parse warning parameters", err)
            data_out["parameters"] = None
    if "ec_area_color" in data_in:
        try:
            colors = data_in["ec_area_color"].split(" ")
            data_out["color"] = f"#{int(colors[0]):02x}{int(colors[1]):02x}"
            data_out["color"] += f"{int(colors[2]):02x}"
        except Exception as err:  # pylint: disable=broad-exception-caught
            log_exception("Failed to parse warning color", err)
            data_out["color"] = "#000000"

    return data_out


# pylint: disable=too-many-instance-attributes
class DwdWeatherWarningsAPI:
    """Retrieve current and expected weather warnings from DWD.

    Check data_valid before using the warning levels, warning lists and
    last_update; these are None when loading or parsing fails. A previously
    resolved warncell_id and warncell_name may remain available. Individual
    values in a warning dictionary can be None even when data_valid is True.

    See the README for the full attribute and warning dictionary descriptions.
    """

    def __init__(
        self,
        identifier: int | str | tuple[object, object],
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        """
        Init DWD weather warnings.

        Parameters
        ----------
        identifier : str, int or tuple
            a valid warncell id, name or location (latitude, longitude)
            https://github.com/stephan192/dwdwfsapi/blob/master/docs/
            warncells.md
        timeout : float
            timeout in seconds for each request
        """
        self.data_valid: bool = False
        self.warncell_id: int | None = None
        self.warncell_name: str | None = None
        self.__identifier: int | str | tuple[object, object] | None = None
        self.__query: dict[str, str] | None = None
        self.__timeout: float = normalize_timeout(timeout)
        self.last_update: datetime | None = None
        self.current_warning_level: int | None = None
        self.current_warnings: list[dict[str, Any]] | None = None
        self.expected_warning_level: int | None = None
        self.expected_warnings: list[dict[str, Any]] | None = None

        # Identifier must be either integer or string
        if not isinstance(identifier, (int, str, tuple)):
            return
        # Tuple version must consist of 2 values (latitude and longitude)
        if isinstance(identifier, tuple) and len(identifier) != 2:
            return

        self.__identifier = identifier
        self.update()

    def __bool__(self) -> bool:
        """Return the data_valid attribute."""
        return self.data_valid

    def __len__(self) -> int:
        """Return the sum of current and expected warnings."""
        if self.data_valid:
            length = len(self.current_warnings) + len(self.expected_warnings)
        else:
            length = 0
        return length

    def __str__(self) -> str:
        """Return a short overview about the actual status."""
        if self.data_valid:
            retval = f"{len(self.current_warnings)} current and"
            retval += f" {len(self.expected_warnings)} expected warnings"
            retval += f" issued by DWD for '{self.warncell_name}'"
        else:
            retval = "No valid data available"
        return retval

    def update(self) -> None:
        """Update data by querying DWD server and parsing result."""
        if self.__query is None:
            self.__generate_query()
            if self.__query is None:
                return

        json_data = query_dwd(**self.__query, timeout=self.__timeout)

        if json_data is not None:
            self.__parse_result(json_data)
        else:
            self.data_valid = False
            self.last_update = None
            self.current_warning_level = None
            self.current_warnings = None
            self.expected_warning_level = None
            self.expected_warnings = None

    def __generate_query(self) -> None:
        """Determine the warning region to which the identifier belongs."""
        if self.__identifier is None:
            return

        weather_warnings_query_mapping = {
            "dwd:Warngebiete_Gemeinden": "dwd:Warnungen_Gemeinden",
            "dwd:Warngebiete_Kreise": "dwd:Warnungen_Landkreise",
            "dwd:Warngebiete_Binnenseen": "dwd:Warnungen_Binnenseen",
            "dwd:Warngebiete_Kueste": "dwd:Warnungen_Kueste",
        }

        region_query = {}
        # Numbers represent warncell ids
        if isinstance(self.__identifier, int) or (
            isinstance(self.__identifier, str) and self.__identifier.isnumeric()
        ):
            region_query["CQL_FILTER"] = f"WARNCELLID='{self.__identifier}'"
        # Strings represent warncell names
        elif isinstance(self.__identifier, str):
            region_query["CQL_FILTER"] = f"NAME='{self.__identifier}'"
        # Tuples represent gps locations (latitude, longitude)
        elif isinstance(self.__identifier, tuple):
            region_query["CQL_FILTER"] = (
                f"CONTAINS(SHAPE, Point({self.__identifier[0]} {self.__identifier[1]}))"
            )

        for region, mapping in weather_warnings_query_mapping.items():
            region_query["typeName"] = region
            result = query_dwd(**region_query, timeout=self.__timeout)
            if result is None:
                continue
            try:
                if result["numberReturned"] > 0:
                    self.warncell_id = result["features"][0]["properties"]["WARNCELLID"]
                    self.warncell_name = result["features"][0]["properties"]["NAME"]
                    # More than one match found. Can only happen if search is
                    # done by name.
                    if result["numberReturned"] > 1:
                        self.warncell_name += " (not unique use ID!)"

                    self.__query = {"typeName": mapping}
                    # Special handling for counties
                    if region == "dwd:Warngebiete_Kreise":
                        self.__query["CQL_FILTER"] = (
                            f"GC_WARNCELLID='{self.warncell_id}'"
                        )
                    else:
                        self.__query["CQL_FILTER"] = f"WARNCELLID='{self.warncell_id}'"
                    break
            except (KeyError, IndexError, TypeError) as err:
                log_exception("Failed to parse weather warnings region response", err)
                self.warncell_id = None
                self.warncell_name = None
                self.__query = None
                return

    def __parse_result(self, json_obj: dict[str, Any]) -> None:
        """Parse the retrieved data."""
        try:
            current_maxlevel = 0
            expected_maxlevel = 0
            current_warnings = []
            expected_warnings = []

            if json_obj["timeStamp"]:
                try:
                    self.last_update = datetime.fromisoformat(json_obj["timeStamp"])
                except Exception as err:  # pylint: disable=broad-exception-caught
                    log_exception("Failed to parse warning timestamp", err)
                    self.last_update = datetime.now(UTC)
            else:
                self.last_update = datetime.now(UTC)

            if json_obj["numberReturned"]:
                for feature in json_obj["features"]:
                    warning = convert_warning_data(feature["properties"])

                    if warning["urgency"] == "immediate":
                        current_warnings.append(warning)
                        current_maxlevel = max(warning["level"], current_maxlevel)
                    else:
                        expected_warnings.append(warning)
                        expected_maxlevel = max(warning["level"], expected_maxlevel)

            self.current_warning_level = current_maxlevel
            self.current_warnings = current_warnings

            self.expected_warning_level = expected_maxlevel
            self.expected_warnings = expected_warnings
            self.data_valid = True

        except Exception as err:  # pylint: disable=broad-exception-caught
            log_exception("Failed to parse warning response", err)
            self.data_valid = False
            self.last_update = None
            self.current_warning_level = None
            self.current_warnings = None
            self.expected_warning_level = None
            self.expected_warnings = None
