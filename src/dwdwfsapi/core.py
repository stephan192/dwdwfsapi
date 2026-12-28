"""

Collection of the core functions needed to communicate with the geoserver.

The geoserver is operated by the Deutscher Wetterdienst (DWD).
https://maps.dwd.de

"""

import logging
import math
import re
import traceback
import urllib.parse
from json import JSONDecodeError
from pathlib import Path
from typing import Any

import requests

LOGGER = logging.getLogger(__package__)

DEFAULT_WFS_VERSION = "2.0.0"
DEFAULT_WFS_REQUEST = "GetFeature"
DEFAULT_WFS_OUTPUTFORMAT = "application/json"
DEFAULT_TIMEOUT = 10.0

_COORDINATE = r"(?:%2B|%2D|[+-])?(?:\d+(?:\.\d*)?|\.\d+)(?:e(?:%2B|%2D|[+-])?\d+)?"
_LOCATION_FILTER = re.compile(
    r"(?P<prefix>CONTAINS(?:%28|\()SHAPE(?:%2C|,)(?:%20|\+|\s)*"
    r"Point(?:%28|\())"
    rf"(?P<latitude>{_COORDINATE})(?P<separator>(?:%20|\+|\s)+)"
    rf"(?P<longitude>{_COORDINATE})(?P<suffix>(?:%29|\))(?:%29|\)))",
    re.IGNORECASE,
)


def log_exception(message: str, error: Exception) -> None:
    """Log a caught exception with its type and originating file and line."""
    if LOGGER.isEnabledFor(logging.DEBUG):
        frame = traceback.extract_tb(error.__traceback__)[-1]
        LOGGER.debug(
            "%s [%s] (%s line %s): %s",
            message,
            type(error).__name__,
            Path(frame.filename).name,
            frame.lineno,
            error,
            stacklevel=2,
        )


def normalize_timeout(timeout: float) -> float:
    """Return a valid timeout or use the default."""
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
        LOGGER.debug(
            "Invalid timeout; using the default timeout of %s seconds.",
            DEFAULT_TIMEOUT,
        )
        return DEFAULT_TIMEOUT
    try:
        finite = math.isfinite(timeout)
    except OverflowError:
        finite = False
    if timeout <= 0 or not finite:
        LOGGER.debug(
            "Invalid timeout; using the default timeout of %s seconds.",
            DEFAULT_TIMEOUT,
        )
        return DEFAULT_TIMEOUT
    return timeout


def format_http_status(status_code: int, reason: str | None) -> str:
    """Format an HTTP status code and optional reason."""
    return f"HTTP {status_code} {reason}" if reason else f"HTTP {status_code}"


def format_fetch_error_details(error: Exception) -> str:
    """Return HTTP and exception details for a fetch error."""
    details = []
    response = getattr(error, "response", None)
    status_code = getattr(response, "status_code", None)
    reason = getattr(response, "reason", None)
    if status_code is not None:
        details.append(format_http_status(status_code, reason))

    error_type = type(error).__name__
    if error_type not in (None, "", "Exception"):
        details.append(error_type)
    return f" [{'; '.join(details)}]" if details else ""


def sanitize_url(url: str) -> str:
    """Round location-filter coordinates to one decimal place."""

    def round_coordinates(match: re.Match[str]) -> str:
        latitude = float(urllib.parse.unquote(match.group("latitude")))
        longitude = float(urllib.parse.unquote(match.group("longitude")))
        return (
            f"{match.group('prefix')}{latitude:.1f}{match.group('separator')}"
            f"{longitude:.1f}{match.group('suffix')}"
        )

    return _LOCATION_FILTER.sub(round_coordinates, url)


def fetch_json(url: str, timeout: float = DEFAULT_TIMEOUT) -> Any:
    """Fetch data via json."""
    try:
        resp = requests.get(url=url, timeout=timeout)
        resp.raise_for_status()
        if resp.status_code != 200:
            if LOGGER.isEnabledFor(logging.DEBUG):
                LOGGER.debug(
                    "Failed to fetch %s [%s]: Unexpected HTTP status",
                    sanitize_url(url),
                    sanitize_url(format_http_status(resp.status_code, resp.reason)),
                )
            return None
        return resp.json()
    except (requests.exceptions.RequestException, JSONDecodeError) as err:
        if LOGGER.isEnabledFor(logging.DEBUG):
            LOGGER.debug(
                "Failed to fetch %s%s: %s",
                sanitize_url(url),
                sanitize_url(format_fetch_error_details(err)),
                sanitize_url(str(err)),
            )
        return None


def query_dwd(*, timeout: float = DEFAULT_TIMEOUT, **kwargs: str) -> Any:
    """Retrive data from DWD server."""
    # pylint: disable=too-many-branches
    # Make all keys lowercase and escape all values
    kwargs = {k.lower(): urllib.parse.quote(v) for k, v in kwargs.items()}

    # Build the query
    query = "https://maps.dwd.de/geoserver/dwd/ows?service=WFS"
    if "version" in kwargs:
        query += f"&version={kwargs['version']}"
    else:
        query += f"&version={DEFAULT_WFS_VERSION}"
    if "request" in kwargs:
        query += f"&request={kwargs['request']}"
    else:
        query += f"&request={DEFAULT_WFS_REQUEST}"
    if "typename" in kwargs:
        query += f"&typeName={kwargs['typename']}"
    else:
        # Query doesn't make sense without typeName
        return None
    if "cql_filter" in kwargs:
        query += f"&CQL_FILTER={kwargs['cql_filter']}"
    if "outputformat" in kwargs:
        query += f"&OutputFormat={kwargs['outputformat']}"
    else:
        query += f"&OutputFormat={DEFAULT_WFS_OUTPUTFORMAT}"
    # Finally query the dwd geoserver
    return fetch_json(url=query, timeout=timeout)
