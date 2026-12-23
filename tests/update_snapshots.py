"""Refresh captured DWD WFS responses for deterministic snapshot tests."""

import json
import re
from datetime import UTC, datetime
from pathlib import Path

import requests

if __package__:
    # pylint: disable-next=relative-beyond-top-level
    from .snapshot_urls import SNAPSHOT_URLS
else:
    from snapshot_urls import SNAPSHOT_URLS

SNAPSHOT_DIR = Path(__file__).parent / "snapshots"
SNAPSHOT_URLS_FILE = Path(__file__).with_name("snapshot_urls.py")


def invalid_payload(snapshot_now: datetime) -> bytes:
    """Create an empty DWD response with the current update timestamp."""
    payload = {
        "timeStamp": snapshot_now.isoformat(timespec="seconds"),
        "numberReturned": 0,
        "features": [],
    }
    return json.dumps(payload, ensure_ascii=False).encode("utf-8")


def update_snapshot_now(snapshot_now: datetime) -> None:
    """Persist the fixed fallback datetime used by snapshot tests."""
    source = SNAPSHOT_URLS_FILE.read_text(encoding="utf-8")
    arguments = (
        f"{snapshot_now.year}, {snapshot_now.month}, {snapshot_now.day}, "
        f"{snapshot_now.hour}, {snapshot_now.minute}, "
        f"{snapshot_now.second}"
    )
    replacement = f"SNAPSHOT_NOW = datetime({arguments}, tzinfo=UTC)"
    updated = re.sub(
        r"^SNAPSHOT_NOW = datetime\(.*\)$",
        replacement,
        source,
        count=1,
        flags=re.MULTILINE,
    )
    SNAPSHOT_URLS_FILE.write_text(updated, encoding="utf-8", newline="\n")


def minimize_payload(filename: str, payload: bytes) -> bytes:
    """Keep only properties consumed by the corresponding parser."""
    data = json.loads(payload)
    features = []

    if "_forecast.json" in filename:
        seen_properties = set()
        if "bioweather_" in filename:
            property_keys = (
                "FORECAST_DATE",
                "EC_II",
                "PARAMETER_NAME",
                "BIOWETTERINT",
                "PARAMETER_VALUE",
                "EC_AREA_COLOR",
            )
        elif "pollenflight_" in filename:
            property_keys = (
                "FORECAST_DATE",
                "EC_II",
                "PARAMETER_NAME",
                "POLLENINT",
                "PARAMETER_VALUE",
                "EC_AREA_COLOR",
            )
        else:
            property_keys = (
                "ONSET",
                "EXPIRES",
                "EVENT",
                "EC_II",
                "HEADLINE",
                "DESCRIPTION",
                "INSTRUCTION",
                "URGENCY",
                "SEVERITY",
                "PARAMETERNAME",
                "PARAMETERVALUE",
                "EC_AREA_COLOR",
            )

        for feature in data.get("features", []):
            properties = feature.get("properties", {})
            minimized_properties = {
                key: properties[key] for key in property_keys if key in properties
            }
            property_key = json.dumps(
                minimized_properties,
                sort_keys=True,
                ensure_ascii=False,
            )
            if property_key not in seen_properties:
                seen_properties.add(property_key)
                features.append({"properties": minimized_properties})
    else:
        seen_properties = set()
        for feature in data.get("features", []):
            properties = feature.get("properties", {})
            minimized = {
                "properties": {
                    key: properties[key]
                    for key in (
                        "GF",
                        "GEN",
                        "WARNCELLID",
                        "NAME",
                    )
                    if key in properties
                }
            }
            if filename.startswith("weatherwarnings_gps_"):
                minimized["geometry"] = feature.get("geometry")
            property_key = json.dumps(
                minimized,
                sort_keys=True,
                ensure_ascii=False,
            )
            if property_key not in seen_properties:
                seen_properties.add(property_key)
                features.append(minimized)

    minimized_payload = {
        "timeStamp": data.get("timeStamp"),
        "numberReturned": len(features),
        "features": features,
    }
    return json.dumps(
        minimized_payload,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")


def refresh() -> None:
    """Refresh fixed DWD WFS JSON snapshots."""
    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    snapshot_now = datetime.now(UTC)
    update_snapshot_now(snapshot_now)

    for filename, url in SNAPSHOT_URLS.items():
        response = requests.get(url=url, timeout=30)
        response.raise_for_status()
        (SNAPSHOT_DIR / filename).write_bytes(
            minimize_payload(filename, response.content)
        )

    (SNAPSHOT_DIR / "invalid_query.json").write_bytes(invalid_payload(snapshot_now))


if __name__ == "__main__":
    refresh()
