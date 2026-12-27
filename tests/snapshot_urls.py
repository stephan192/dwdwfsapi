"""Fixed DWD WFS URLs and filenames for snapshot tests."""

import urllib.parse
from datetime import UTC, datetime
from pathlib import Path

from requests import Response

from dwdwfsapi import bioweather, core, pollenflight, weatherwarnings


def dwd_url(type_name: str, cql_filter: str | None = None) -> str:
    """Build a DWD WFS URL matching core.query_dwd."""
    url = (
        "https://maps.dwd.de/geoserver/dwd/ows?"
        "service=WFS&version=2.0.0&request=GetFeature"
        f"&typeName={urllib.parse.quote(type_name)}"
    )
    if cql_filter is not None:
        url += f"&CQL_FILTER={urllib.parse.quote(cql_filter)}"
    return url + "&OutputFormat=application/json"


SNAPSHOT_URLS = {
    # Bioweather: IDs
    "bioweather_id_2_region.json": dwd_url("dwd:Biowettergebiete", "GF='2'"),
    "bioweather_id_2_forecast.json": dwd_url("dwd:Biowettervorhersage", "GF='2'"),
    "bioweather_id_7_region.json": dwd_url("dwd:Biowettergebiete", "GF='7'"),
    "bioweather_id_7_forecast.json": dwd_url("dwd:Biowettervorhersage", "GF='7'"),
    # Bioweather: names
    "bioweather_name_4_region.json": dwd_url(
        "dwd:Biowettergebiete",
        "GEN LIKE '%Östliches und südliches Niedersachsen%'",
    ),
    "bioweather_name_4_forecast.json": dwd_url("dwd:Biowettervorhersage", "GF='4'"),
    "bioweather_name_11_region.json": dwd_url(
        "dwd:Biowettergebiete",
        "GEN LIKE '%Schwaben, Oberbayern%'",
    ),
    "bioweather_name_11_forecast.json": dwd_url("dwd:Biowettervorhersage", "GF='11'"),
    # Pollenflight: IDs
    "pollenflight_id_11_region.json": dwd_url("dwd:Pollenfluggebiete", "GF='11'"),
    "pollenflight_id_11_forecast.json": dwd_url("dwd:Pollenflug", "GF='11'"),
    "pollenflight_id_62_region.json": dwd_url("dwd:Pollenfluggebiete", "GF='62'"),
    "pollenflight_id_62_forecast.json": dwd_url("dwd:Pollenflug", "GF='62'"),
    "pollenflight_id_122_region.json": dwd_url("dwd:Pollenfluggebiete", "GF='122'"),
    "pollenflight_id_122_forecast.json": dwd_url("dwd:Pollenflug", "GF='122'"),
    # Pollenflight: names
    "pollenflight_name_20_region.json": dwd_url(
        "dwd:Pollenfluggebiete",
        "GEN LIKE '%Mecklenburg-Vorpommern%'",
    ),
    "pollenflight_name_20_forecast.json": dwd_url("dwd:Pollenflug", "GF='20'"),
    "pollenflight_name_92_region.json": dwd_url(
        "dwd:Pollenfluggebiete",
        "GEN LIKE '%Rhein-Main%'",
    ),
    "pollenflight_name_92_forecast.json": dwd_url("dwd:Pollenflug", "GF='92'"),
    "pollenflight_name_112_region.json": dwd_url(
        "dwd:Pollenfluggebiete",
        "GEN LIKE '%Hohenlohe/mittlerer Neckar/Oberschwaben%'",
    ),
    "pollenflight_name_112_forecast.json": dwd_url("dwd:Pollenflug", "GF='112'"),
    # Weather warnings: municipality IDs
    "weatherwarnings_id_808436003_region.json": dwd_url(
        "dwd:Warngebiete_Gemeinden",
        "WARNCELLID='808436003'",
    ),
    "weatherwarnings_id_808436003_forecast.json": dwd_url(
        "dwd:Warnungen_Gemeinden",
        "WARNCELLID='808436003'",
    ),
    "weatherwarnings_name_809179142_region.json": dwd_url(
        "dwd:Warngebiete_Gemeinden",
        "NAME='Gemeinde Olching'",
    ),
    "weatherwarnings_name_809179142_forecast.json": dwd_url(
        "dwd:Warnungen_Gemeinden",
        "WARNCELLID='809179142'",
    ),
    # Weather warnings: county IDs
    "weatherwarnings_id_106439000_region.json": dwd_url(
        "dwd:Warngebiete_Kreise",
        "WARNCELLID='106439000'",
    ),
    "weatherwarnings_id_106439000_forecast.json": dwd_url(
        "dwd:Warnungen_Landkreise",
        "GC_WARNCELLID='106439000'",
    ),
    "weatherwarnings_name_103359000_region.json": dwd_url(
        "dwd:Warngebiete_Kreise",
        "NAME='Kreis Stade'",
    ),
    "weatherwarnings_name_103359000_forecast.json": dwd_url(
        "dwd:Warnungen_Landkreise",
        "GC_WARNCELLID='103359000'",
    ),
    # Weather warnings: lake IDs
    "weatherwarnings_id_209903000_region.json": dwd_url(
        "dwd:Warngebiete_Binnenseen",
        "WARNCELLID='209903000'",
    ),
    "weatherwarnings_id_209903000_forecast.json": dwd_url(
        "dwd:Warnungen_Binnenseen",
        "WARNCELLID='209903000'",
    ),
    "weatherwarnings_name_209906000_region.json": dwd_url(
        "dwd:Warngebiete_Binnenseen",
        "NAME='Wörthsee'",
    ),
    "weatherwarnings_name_209906000_forecast.json": dwd_url(
        "dwd:Warnungen_Binnenseen",
        "WARNCELLID='209906000'",
    ),
    # Weather warnings: coast IDs
    "weatherwarnings_id_501000002_region.json": dwd_url(
        "dwd:Warngebiete_Kueste",
        "WARNCELLID='501000002'",
    ),
    "weatherwarnings_id_501000002_forecast.json": dwd_url(
        "dwd:Warnungen_Kueste",
        "WARNCELLID='501000002'",
    ),
    "weatherwarnings_name_501000008_region.json": dwd_url(
        "dwd:Warngebiete_Kueste",
        "NAME='Östlich Rügen'",
    ),
    "weatherwarnings_name_501000008_forecast.json": dwd_url(
        "dwd:Warnungen_Kueste",
        "WARNCELLID='501000008'",
    ),
    # Weather warnings: GPS locations
    "weatherwarnings_gps_803402000_region.json": dwd_url(
        "dwd:Warngebiete_Gemeinden",
        "CONTAINS(SHAPE, Point(53.34108422289897 7.1901377643426745))",
    ),
    "weatherwarnings_gps_803402000_forecast.json": dwd_url(
        "dwd:Warnungen_Gemeinden",
        "WARNCELLID='803402000'",
    ),
    "weatherwarnings_gps_714713005_region.json": dwd_url(
        "dwd:Warngebiete_Gemeinden",
        "CONTAINS(SHAPE, Point(51.34854410136008 12.371143867332414))",
    ),
    "weatherwarnings_gps_714713005_forecast.json": dwd_url(
        "dwd:Warnungen_Gemeinden",
        "WARNCELLID='714713005'",
    ),
}

SNAPSHOT_DIR = Path(__file__).parent / "snapshots"
URL_FILES = {url: filename for filename, url in SNAPSHOT_URLS.items()}
SNAPSHOT_NOW = datetime(2026, 12, 23, 7, 52, 0, tzinfo=UTC)


class SnapshotDatetime(datetime):
    """Fixed datetime used when snapshot data has no server timestamp."""

    @classmethod
    def now(cls, tz=None):
        if tz is None:
            return cls(
                SNAPSHOT_NOW.year,
                SNAPSHOT_NOW.month,
                SNAPSHOT_NOW.day,
                SNAPSHOT_NOW.hour,
                SNAPSHOT_NOW.minute,
                SNAPSHOT_NOW.second,
                SNAPSHOT_NOW.microsecond,
            )
        return cls(
            SNAPSHOT_NOW.year,
            SNAPSHOT_NOW.month,
            SNAPSHOT_NOW.day,
            SNAPSHOT_NOW.hour,
            SNAPSHOT_NOW.minute,
            SNAPSHOT_NOW.second,
            SNAPSHOT_NOW.microsecond,
            tzinfo=tz,
        )

    @classmethod
    def fromisoformat(cls, date_string):
        parsed = super().fromisoformat(date_string)
        return cls(
            parsed.year,
            parsed.month,
            parsed.day,
            parsed.hour,
            parsed.minute,
            parsed.second,
            parsed.microsecond,
            tzinfo=parsed.tzinfo,
            fold=parsed.fold,
        )


def install_snapshot_get(monkeypatch, timeouts: list[float] | None = None) -> None:
    """Replay the captured DWD response for the requested URL."""

    monkeypatch.setattr(bioweather, "datetime", SnapshotDatetime)
    monkeypatch.setattr(pollenflight, "datetime", SnapshotDatetime)
    monkeypatch.setattr(weatherwarnings, "datetime", SnapshotDatetime)

    def snapshot_get(url: str, timeout: float = 10.0, **kwargs) -> Response:
        del kwargs
        if timeouts is not None:
            timeouts.append(timeout)
        response = Response()
        response.status_code = 200
        filename = URL_FILES.get(url)
        if filename is None:
            filename = "invalid_query.json"
        response._content = (  # pylint: disable=protected-access
            SNAPSHOT_DIR / filename
        ).read_bytes()
        return response

    monkeypatch.setattr(core.requests, "get", snapshot_get)
