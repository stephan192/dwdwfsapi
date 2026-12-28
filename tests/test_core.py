"""Tests for shared request helpers and public timeout arguments."""

import logging
import urllib.parse
from json import JSONDecodeError
from types import SimpleNamespace

import pytest
from requests import Response
from requests.exceptions import ConnectionError as RequestsConnectionError
from requests.exceptions import HTTPError

from dwdwfsapi.core import (
    DEFAULT_TIMEOUT,
    fetch_json,
    format_fetch_error_details,
    log_exception,
    normalize_timeout,
    sanitize_url,
)


def test_log_exception_includes_source_filename_and_line(caplog):
    """Include the originating filename and line in exception logs."""
    try:
        raise ValueError("invalid value")
    except ValueError as error:
        with caplog.at_level(logging.DEBUG, logger="dwdwfsapi"):
            log_exception("Request failed", error)

    record = caplog.records[-1]
    assert record.getMessage().startswith(
        "Request failed [ValueError] (test_core.py line "
    )
    assert record.getMessage().endswith("): invalid value")


@pytest.mark.parametrize("timeout", [1, 10.0, 0.5])
def test_normalize_timeout_preserves_valid_values(timeout):
    """Keep valid timeout values unchanged."""
    assert normalize_timeout(timeout) == timeout


@pytest.mark.parametrize(
    "timeout", [None, "10", True, 0, -1, float("nan"), float("inf")]
)
def test_normalize_timeout_uses_default_for_invalid_values(timeout, caplog):
    """Fall back to the default for invalid timeout values."""
    with caplog.at_level(logging.DEBUG, logger="dwdwfsapi"):
        assert normalize_timeout(timeout) == DEFAULT_TIMEOUT

    assert "Invalid timeout; using the default timeout of 10.0 seconds." in caplog.text
    assert caplog.records[-1].levelno == logging.DEBUG


def test_format_fetch_error_details_includes_http_status_and_reason():
    """Format the HTTP status, reason, and exception type."""
    response = SimpleNamespace(status_code=503, reason="Service Unavailable")
    error = HTTPError("503 Server Error", response=response)

    assert format_fetch_error_details(error) == (
        " [HTTP 503 Service Unavailable; HTTPError]"
    )


def test_format_fetch_error_details_includes_exception_type():
    """Format the exception type when there is no HTTP response."""
    error = RequestsConnectionError("network failure")

    assert format_fetch_error_details(error) == " [ConnectionError]"


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (
            "https://example.com/?CQL_FILTER=CONTAINS%28SHAPE%2C%20Point%28"
            "52.5145%2013.3501%29%29&other=value",
            "https://example.com/?CQL_FILTER=CONTAINS%28SHAPE%2C%20Point%28"
            "52.5%2013.4%29%29&other=value",
        ),
        (
            "https://example.com/?CQL_FILTER=CONTAINS(SHAPE, Point(52.5145 13.3501))",
            "https://example.com/?CQL_FILTER=CONTAINS(SHAPE, Point(52.5 13.4))",
        ),
        (
            "https://example.com/?CQL_FILTER=CONTAINS%28SHAPE%2C%20Point%28"
            "5.25145e%2B1%201.33501e%2B1%29%29",
            "https://example.com/?CQL_FILTER=CONTAINS%28SHAPE%2C%20Point%28"
            "52.5%2013.4%29%29",
        ),
        (
            "https://example.com/?value=52.5145",
            "https://example.com/?value=52.5145",
        ),
    ],
)
def test_sanitize_url(url, expected):
    """Round coordinates only in the weather-warning location filter."""
    assert sanitize_url(url) == expected


@pytest.mark.parametrize("failure", ["status", "http_error"])
def test_fetch_json_sanitizes_location_in_logs(monkeypatch, caplog, failure):
    """Keep precise coordinates in the request but not in fetch failure logs."""
    query = "CONTAINS(SHAPE, Point(52.5145 13.3501))"
    url = "https://example.com/?CQL_FILTER=" + urllib.parse.quote(query)
    requested_urls = []

    def get(**kwargs):
        requested_urls.append(kwargs["url"])
        response = Response()
        response.status_code = 503 if failure == "http_error" else 206
        response.reason = (
            "Service Unavailable" if failure == "http_error" else "Partial Content"
        )
        response.url = kwargs["url"]
        return response

    monkeypatch.setattr("dwdwfsapi.core.requests.get", get)
    with caplog.at_level(logging.DEBUG, logger="dwdwfsapi"):
        assert fetch_json(url) is None

    assert requested_urls == [url]
    assert "52.5145" not in caplog.text
    assert "13.3501" not in caplog.text
    assert "52.5" in caplog.text
    assert "13.4" in caplog.text
    assert caplog.records[-1].exc_info is None
    if failure == "http_error":
        assert "HTTP 503 Service Unavailable; HTTPError" in caplog.text


def test_fetch_json_logs_http_failure_and_returns_none(monkeypatch, caplog):
    """Log unsuccessful HTTP responses without changing the return contract."""
    url = "https://example.com/data"
    response = SimpleNamespace(status_code=503, reason="Service Unavailable")

    def raise_for_status():
        raise HTTPError("503 Server Error", response=response)

    response.raise_for_status = raise_for_status
    monkeypatch.setattr("dwdwfsapi.core.requests.get", lambda **kwargs: response)

    with caplog.at_level(logging.DEBUG, logger="dwdwfsapi"):
        assert fetch_json(url) is None

    assert url in caplog.text
    assert "HTTP 503 Service Unavailable; HTTPError" in caplog.text


@pytest.mark.parametrize(
    ("status_code", "reason", "http_detail"),
    [
        (201, "Created", "HTTP 201 Created"),
        (206, "Partial Content", "HTTP 206 Partial Content"),
        (304, None, "HTTP 304"),
    ],
)
def test_fetch_json_rejects_non_200_responses(
    monkeypatch, caplog, status_code, reason, http_detail
):
    """Reject valid JSON responses unless the HTTP status is exactly 200."""
    response = Response()
    response.status_code = status_code
    response.reason = reason
    response._content = b'{"numberReturned": 0}'  # pylint: disable=protected-access
    monkeypatch.setattr("dwdwfsapi.core.requests.get", lambda **kwargs: response)

    with caplog.at_level(logging.DEBUG, logger="dwdwfsapi"):
        assert fetch_json("https://example.com/data") is None

    assert len(caplog.records) == 1
    assert caplog.records[0].getMessage() == (
        f"Failed to fetch https://example.com/data [{http_detail}]: "
        "Unexpected HTTP status"
    )
    assert caplog.records[0].exc_info is None


def test_fetch_json_logs_request_exception_details_and_returns_none(
    monkeypatch, caplog
):
    """Include the exception type when logging request failures."""
    url = "https://example.com/data"
    failure = RequestsConnectionError("network failure")

    def fail(**kwargs):
        raise failure

    monkeypatch.setattr("dwdwfsapi.core.requests.get", fail)

    with caplog.at_level(logging.DEBUG, logger="dwdwfsapi"):
        assert fetch_json(url) is None

    assert url in caplog.text
    assert str(failure) in caplog.text
    assert "ConnectionError" in caplog.text
    assert "Traceback" not in caplog.records[-1].getMessage()
    assert caplog.records[-1].exc_info is None


def test_fetch_json_logs_json_decode_error_and_returns_none(monkeypatch, caplog):
    """Include the exception type when logging invalid JSON."""
    url = "https://example.com/data"

    def fail():
        raise JSONDecodeError("invalid JSON", "", 0)

    response = SimpleNamespace(
        status_code=200, raise_for_status=lambda: None, json=fail
    )
    monkeypatch.setattr("dwdwfsapi.core.requests.get", lambda **kwargs: response)

    with caplog.at_level(logging.DEBUG, logger="dwdwfsapi"):
        assert fetch_json(url) is None

    assert url in caplog.text
    assert "invalid JSON" in caplog.text
    assert "JSONDecodeError" in caplog.text
    assert "Traceback" not in caplog.records[-1].getMessage()
    assert caplog.records[-1].exc_info is None
