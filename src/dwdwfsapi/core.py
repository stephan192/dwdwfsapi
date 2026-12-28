"""

Collection of the core functions needed to communicate with the geoserver.

The geoserver is operated by the Deutscher Wetterdienst (DWD).
https://maps.dwd.de

"""

import logging
import math
import urllib.parse
from json import JSONDecodeError
from typing import Any

import requests

LOGGER = logging.getLogger(__package__)

DEFAULT_WFS_VERSION = "2.0.0"
DEFAULT_WFS_REQUEST = "GetFeature"
DEFAULT_WFS_OUTPUTFORMAT = "application/json"
DEFAULT_TIMEOUT = 10.0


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


def fetch_json(url: str, timeout: float = DEFAULT_TIMEOUT) -> Any:
    """Fetch data via json."""
    try:
        resp = requests.get(url=url, timeout=timeout)
        resp.raise_for_status()
        if resp.status_code != 200:
            LOGGER.debug(
                "Failed to fetch %s [%s]: Unexpected HTTP status",
                url,
                format_http_status(resp.status_code, resp.reason),
            )
            return None
        return resp.json()
    except (requests.exceptions.RequestException, JSONDecodeError) as err:
        LOGGER.debug(
            "Failed to fetch %s%s: %s",
            url,
            format_fetch_error_details(err),
            err,
            exc_info=True,
        )
        return None


def query_dwd(*, timeout: float = DEFAULT_TIMEOUT, **kwargs):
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
