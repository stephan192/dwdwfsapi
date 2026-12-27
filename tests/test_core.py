"""Tests for shared request helpers and public timeout arguments."""

import pytest

from dwdwfsapi.core import DEFAULT_TIMEOUT, normalize_timeout


@pytest.mark.parametrize("timeout", [1, 10.0, 0.5])
def test_normalize_timeout_preserves_valid_values(timeout):
    """Keep valid timeout values unchanged."""
    assert normalize_timeout(timeout) == timeout


@pytest.mark.parametrize(
    "timeout", [None, "10", True, 0, -1, float("nan"), float("inf")]
)
def test_normalize_timeout_uses_default_for_invalid_values(timeout):
    """Fall back to the default for invalid timeout values."""
    assert normalize_timeout(timeout) == DEFAULT_TIMEOUT
