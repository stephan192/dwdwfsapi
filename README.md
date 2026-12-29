# dwdwfsapi

Python client to retrieve data provided by DWD via their geoserver WFS API

The DWD (Deutscher Wetterdienst) publishes various weather information for Germany.
The data is published via their [Geoserver](https://maps.dwd.de). For a more information have a look [here](https://www.dwd.de/DE/leistungen/geodienste/geodienste.html) and [here](https://maps.dwd.de/geoserver/wfs?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetCapabilities).

## Install

```
pip install dwdwfsapi
```

## Usage

The WFS API currently consists of three modules. One for retrieving the current weather warnings, one for retrieving the bio weather forecast and one for retrieving the pollen flight forecast.

DWD field values are not consistently type-validated. The types below describe
expected values; unexpected values, including `None`, may occur even when
`data_valid` is `True`.

### Weather warnings module

#### Quickstart example

```python
from dwdwfsapi import DwdWeatherWarningsAPI
dwd = DwdWeatherWarningsAPI('813073088')

if dwd.data_valid:
    print(f"Warncell id: {dwd.warncell_id}")
    print(f"Warncell name: {dwd.warncell_name}")
    print(f"Number of current warnings: {len(dwd.current_warnings)}")
    print(f"Current warning level: {dwd.current_warning_level}")
    print(f"Number of expected warnings: {len(dwd.expected_warnings)}")
    print(f"Expected warning level: {dwd.expected_warning_level}")
    print(f"Last update: {dwd.last_update}")
    print('-----------')
    for warning in dwd.current_warnings:
        print(warning)
        print('-----------')
    for warning in dwd.expected_warnings:
        print(warning)
        print('-----------')
```

Result (formatted for better readability)

```
Warncell id: 813073088
Warncell name: Stadt Stralsund
Number of current warnings: 0
Current warning level: 0
Number of expected warnings: 1
Expected warning level: 1
Last update: 2020-04-18 17:57:29.274000+00:00
-----------
{
    'start_time': datetime.datetime(2020, 4, 18, 23, 0, tzinfo=datetime.timezone.utc),
    'end_time': datetime.datetime(2020, 4, 19, 5, 0, tzinfo=datetime.timezone.utc),
    'event': 'FROST',
    'event_code': 22,
    'headline': 'Amtliche WARNUNG vor FROST',
    'description': 'Es tritt leichter Frost um 0 °C auf. In Bodennähe wird leichter Frost bis -4 °C erwartet.',
    'instruction': None, 'level': 1,
    'parameters':
    {
        'Lufttemperatur': '~0 [°C]',
        'Bodentemperatur': '>-4 [°C]'
    },
    'color': '#ffff00'
}
-----------
```

#### Detailed description

**Methods:**

- **`__init__(identifier, timeout=10.0)`**

  Create a new weather warnings API class instance

  The `identifier` can either be a so called `warncell id` (int), a `warncell name` (str) or a `gps location` (tuple).
  It is heavily advised to use `warncell id` over `warncell name` because the name is not unique in some cases. The
  `gps location` consists of the latitude and longitude in this order. Keeping this order for the tuple is important for
  the query to work correctly.

  If a region layer request fails, including when its response is invalid JSON, the identifier is searched in the
  remaining layers. For GPS locations and names, this can select a different region, which remains in use for subsequent
  updates. If parsing a valid JSON response raises an error, region lookup stops and can be retried on the next `update()`.

  The optional `timeout` specifies the timeout in seconds for each request during initialization and subsequent
  `update()` calls. It defaults to 10 seconds; invalid values fall back to the default.

  A list of valid warncell ids and names can be found in [warncells.md](https://github.com/stephan192/dwdwfsapi/blob/master/docs/warncells.md).

  Method `update()` is automatically called at the end of a successful init.

- **`update()`**

  Update data by querying DWD server and parsing result

  Function should be called regularly, e.g. every 15minutes, to update the data stored in the class attributes.

**Attributes (read only):**

When `data_valid` is `False`, warning levels, warning lists and `last_update` are
`None`. The warncell ID and name are `None` until the warncell is resolved.
Once resolved, they are intentionally retained even if a subsequent warning
request fails and `data_valid` is `False`. When `data_valid` is `True`,
the warning lists are available, but individual warning values may still be
`None`.

- **`data_valid : bool`**

  Indicates whether the response was processed successfully; it does not
  guarantee that every value has been validated

- **`warncell_id : int | None`**

  The id of the selected warncell

- **`warncell_name : str | None`**

  The name of the selected warncell

  If the name is not unique `" (not unique use ID!)"` will be added to the name

- **`last_update : datetime | None`**

  Timestamp of the last update. If the response timestamp is empty or invalid,
  the current UTC time is used instead.

- **`current_warning_level : int | None`**

  Highest currently active warning level

  Range: 0 (=no warning) to 4 (=extreme weather)

- **`current_warnings : list[dict[str, Any]] | None`**

  List containing all currently active warnings ("Wetterwarnungen", urgency="immediate")

  See section warning dictionary for more details

- **`expected_warning_level : int | None`**

  Highest expected warning level

  Range: 0 (=no warning) to 4 (=extreme weather)

- **`expected_warnings : list[dict[str, Any]] | None`**

  List containing all expected warnings ("Vorabinformationen", urgency="future")

  See section warning dictionary for more details

**Warning dictionary**

- **`start_time : datetime | None`**

  Timestamp when the warning starts

- **`end_time : datetime | None`**

  Timestamp when the warning ends

- **`event: str | None`**

  String representation of the warning event

- **`event_code: int`**

  Integer representation of the warning event

- **`headline : str | None`**

  The official warning headline

- **`description : str | None`**

  A details warning description

- **`instruction : str | None`**

  Instructions and safety notices

- **`urgency : str`**

  Warning urgency (either "immediate" or "future")

- **`level : int`**

  Warning level

  Range: 0 (=no warning) to 4 (=extreme weather)

- **`parameters : dict[str, str] | None`**

  Dictionary containing warning specific parameters

- **`color : str`**

  Warning color formatted #rrggbb

#### All stations

Use `get_all_weatherwarning_cells(timeout=10.0)` to fetch the available weather warning cells as
a dictionary mapping cell IDs (strings) to names, or returns `None` if the request fails.
The optional `timeout` is in seconds and defaults to 10. Invalid values fall back to the default.

```python
from dwdwfsapi import get_all_weatherwarning_cells

cells = get_all_weatherwarning_cells()
```

### Bio weather module

#### Quickstart example

```python
from dwdwfsapi import DwdBioWeatherAPI
dwd = DwdBioWeatherAPI(8)

if dwd.data_valid:
    for k, v in dwd.forecast_data.items():
        print(f"{k} - {v['name']}")
        for entry in v["forecast"]:
            print(f"\t{entry['start_time']} : {entry['color']} - {entry['level']} = {entry['impact']}")
```

Result

```
1 - allgemeine Befindensbeeinträchtigungen
        2024-03-15 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-15 12:00:00+00:00 : #37ba29 - 1 = kein Einfluss
        2024-03-16 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-16 12:00:00+00:00 : #006eff - 0 = positiver Einfluss
        2024-03-17 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-17 12:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
2 - Asthma
        2024-03-15 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-15 12:00:00+00:00 : #37ba29 - 1 = kein Einfluss
        2024-03-16 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-16 12:00:00+00:00 : #37ba29 - 1 = kein Einfluss
        2024-03-17 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-17 12:00:00+00:00 : #37ba29 - 1 = kein Einfluss
3 - Herz- und Kreislaufgeschehen (hypotone Form)
        2024-03-15 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-15 12:00:00+00:00 : #37ba29 - 1 = kein Einfluss
        2024-03-16 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-16 12:00:00+00:00 : #37ba29 - 1 = kein Einfluss
        2024-03-17 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-17 12:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
4 - Herz- und Kreislaufgeschehen (hypertone Form)
        2024-03-15 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-15 12:00:00+00:00 : #37ba29 - 1 = kein Einfluss
        2024-03-16 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-16 12:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-17 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-17 12:00:00+00:00 : #37ba29 - 1 = kein Einfluss
5 - rheumatische Beschwerden (degenerativ)
        2024-03-15 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-15 12:00:00+00:00 : #37ba29 - 1 = kein Einfluss
        2024-03-16 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-16 12:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-17 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-17 12:00:00+00:00 : #37ba29 - 1 = kein Einfluss
6 - rheumatische Beschwerden (entzündlich)
        2024-03-15 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-15 12:00:00+00:00 : #37ba29 - 1 = kein Einfluss
        2024-03-16 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-16 12:00:00+00:00 : #37ba29 - 1 = kein Einfluss
        2024-03-17 00:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
        2024-03-17 12:00:00+00:00 : #ffff00 - 2 = geringe Gefährdung
```

#### Detailed description

**Methods:**

- **`__init__(identifier, timeout=10.0)`**

  Create a new bio weather API class instance

  The `identifier` can either be a so called `cell id` (int) or a `cell name` (str).
  It is heavily advised to use `cell id` over `cell name` because the name is not unique in some cases.

  The optional `timeout` specifies the timeout in seconds for each request during initialization and subsequent
  `update()` calls. It defaults to 10 seconds; invalid values fall back to the default.

  A list of valid cell ids and names can be found in [biocells.md](https://github.com/stephan192/dwdwfsapi/blob/master/docs/biocells.md).

  Method `update()` is automatically called at the end of a successful init.

- **`update()`**

  Update data by querying DWD server and parsing result

  Function should be called regularly, e.g. every 12hours, to update the data stored in the class attributes.

**Attributes (read only):**

When `data_valid` is `False`, `forecast_data` and `last_update` are `None`.
The cell ID and name are `None` until the cell is resolved. Once resolved,
they are intentionally retained even if a subsequent forecast request fails
and `data_valid` is `False`.

- **`data_valid : bool`**

  Indicates whether the response was processed successfully; it does not
  guarantee that every value has been validated

- **`cell_id : int | None`**

  The id of the selected cell

- **`cell_name : str | None`**

  The name of the selected ncell

  If the name is not unique `" (not unique use ID!)"` will be added to the name

- **`last_update : datetime | None`**

  Timestamp of the last update. If the response timestamp is empty or invalid,
  the current UTC time is used instead.

- **`forecast_data : dict[Any, dict[str, Any]] | None`**

  Dictionary containing all forecast data

  See section forecast data dictionary for more details

**Forecast data dictionary**

- **`key : int`**

  Data type

- **`name : str`**

  String representation of the data type

- **`forecast : list[dict[str, Any]]`**

  List containing the forecast data

  See section forecast dictionary for more details

**Forecast dictionary**

- **`start_time : datetime`**

  Timestamp when the forecast starts

- **`level : int`**

  Impact level (0 - 3)

- **`impact : str`**

  String representation of the impact level

- **`color : str`**

  Forecast color formatted #rrggbb

#### All stations

Use `get_all_bioweather_cells(timeout=10.0)` to fetch the available bio weather cells as
a dictionary mapping cell IDs (strings) to names, or returns `None` if the request fails.
The optional `timeout` is in seconds and defaults to 10. Invalid values fall back to the default.

```python
from dwdwfsapi import get_all_bioweather_cells

cells = get_all_bioweather_cells()
```

### Pollen flight module

#### Quickstart example

```python
from dwdwfsapi import DwdPollenFlightAPI
dwd = DwdPollenFlightAPI(41)

if dwd.data_valid:
    for k, v in dwd.forecast_data.items():
        print(f"{k} - {v['name']}")
        for entry in v["forecast"]:
            print(f"\t{entry['start_time']} : {entry['color']} - {entry['level']} = {entry['impact']}")
```

Result

```
1 - Hasel
        2024-03-15 00:00:00+00:00 : #ffffff - 0 = keine
        2024-03-16 00:00:00+00:00 : #ffffff - 0 = keine
        2024-03-17 00:00:00+00:00 : #ffffff - 0 = keine
2 - Erle
        2024-03-15 00:00:00+00:00 : #fee391 - 2 = gering
        2024-03-16 00:00:00+00:00 : #fee391 - 3 = gering bis mittel
        2024-03-17 00:00:00+00:00 : #fee391 - 3 = gering bis mittel
8 - Esche
        2024-03-15 00:00:00+00:00 : #fee391 - 2 = gering
        2024-03-16 00:00:00+00:00 : #fee391 - 2 = gering
        2024-03-17 00:00:00+00:00 : #fee391 - 3 = gering bis mittel
3 - Birke
        2024-03-15 00:00:00+00:00 : #ffffff - 0 = keine
        2024-03-16 00:00:00+00:00 : #ffffff - 0 = keine
        2024-03-17 00:00:00+00:00 : #ffffff - 2 = gering
4 - Gräser
        2024-03-15 00:00:00+00:00 : #ffffff - 0 = keine
        2024-03-16 00:00:00+00:00 : #ffffff - 0 = keine
        2024-03-17 00:00:00+00:00 : #ffffff - 0 = keine
5 - Roggen
        2024-03-15 00:00:00+00:00 : #ffffff - 0 = keine
        2024-03-16 00:00:00+00:00 : #ffffff - 0 = keine
        2024-03-17 00:00:00+00:00 : #ffffff - 0 = keine
6 - Beifuß
        2024-03-15 00:00:00+00:00 : #ffffff - 0 = keine
        2024-03-16 00:00:00+00:00 : #ffffff - 0 = keine
        2024-03-17 00:00:00+00:00 : #ffffff - 0 = keine
7 - Ambrosia
        2024-03-15 00:00:00+00:00 : #ffffff - 0 = keine
        2024-03-16 00:00:00+00:00 : #ffffff - 0 = keine
        2024-03-17 00:00:00+00:00 : #ffffff - 0 = keine
```

#### Detailed description

**Methods:**

- **`__init__(identifier, timeout=10.0)`**

  Create a new pollen flight API class instance

  The `identifier` can either be a so called `cell id` (int) or a `cell name` (str).
  It is heavily advised to use `cell id` over `cell name` because the name is not unique in some cases.

  The optional `timeout` specifies the timeout in seconds for each request during initialization and subsequent
  `update()` calls. It defaults to 10 seconds; invalid values fall back to the default.

  A list of valid cell ids and names can be found in [pollencells.md](https://github.com/stephan192/dwdwfsapi/blob/master/docs/pollencells.md).

  Method `update()` is automatically called at the end of a successful init.

- **`update()`**

  Update data by querying DWD server and parsing result

  Function should be called regularly, e.g. every 12hours, to update the data stored in the class attributes.

**Attributes (read only):**

When `data_valid` is `False`, `forecast_data` and `last_update` are `None`.
The cell ID and name are `None` until the cell is resolved. Once resolved,
they are intentionally retained even if a subsequent forecast request fails
and `data_valid` is `False`.

- **`data_valid : bool`**

  Indicates whether the response was processed successfully; it does not
  guarantee that every value has been validated

- **`cell_id : int | None`**

  The id of the selected cell

- **`cell_name : str | None`**

  The name of the selected ncell

  If the name is not unique `" (not unique use ID!)"` will be added to the name

- **`last_update : datetime | None`**

  Timestamp of the last update. If the response timestamp is empty or invalid,
  the current UTC time is used instead.

- **`forecast_data : dict[Any, dict[str, Any]] | None`**

  Dictionary containing all forecast data

  See section forecast data dictionary for more details

**Forecast data dictionary**

- **`key : int`**

  Data type

- **`name : str`**

  String representation of the data type

- **`forecast : list[dict[str, Any]]`**

  List containing the forecast data

  See section forecast dictionary for more details

**Forecast dictionary**

- **`start_time : datetime`**

  Timestamp when the forecast starts

- **`level : int`**

  Impact level (0 - 6)

- **`impact : str`**

  String representation of the impact level

- **`color : str`**

  Forecast color formatted #rrggbb

#### All stations

Use `get_all_pollenflight_cells(timeout=10.0)` to fetch the available pollen flight cells as
a dictionary mapping cell IDs (strings) to names, or returns `None` if the request fails.
The optional `timeout` is in seconds and defaults to 10. Invalid values fall back to the default.

```python
from dwdwfsapi import get_all_pollenflight_cells

cells = get_all_pollenflight_cells()
```

### Logging

The library logs diagnostic information to the `dwdwfsapi` logger at `DEBUG` level.
Coordinates in recognized weather-warning location filters are rounded to one
decimal place in the library's fetch error logs; the original coordinates are used
for requests. Other formats are not sanitized.

**Privacy notice:** Debug logs may contain coordinates, region names or other
request details. Review logs before sharing them.

Fetch failures and unexpected provider or parsing errors generally do not raise
exceptions. API constructors generally return an instance even when loading data
fails. When an update failure is handled, `data_valid` is `False` and the warning
or forecast data and `last_update` are `None`. An already resolved region ID and
name may remain available. The all-cells helper functions return `None` when a
request fails.

Enable debugging with Python logging:

```python
import logging

logging.basicConfig(level=logging.DEBUG)
```