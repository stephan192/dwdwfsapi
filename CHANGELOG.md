## 1.3.1 (2026-12-29)
### Fixed
- Restore the v1.2.1 fallback to later warning region layers when a request fails

## 1.3.0 (2026-12-28)
### Added
- Add configurable request timeouts to the API clients and cell list functions
- Add debug logging and type annotations
- Add deterministic snapshot tests and opt-in live tests

### Changed
- Stop resolving warning regions when a layer request fails or its response is malformed
- Handle malformed region responses in all API clients
- Update documentation, development tasks, and testing workflows

## 1.2.1 (2026-12-13)
### Added
- Add a publish workflow for PyPI

## 1.2.0 (2026-11-17)
### Added
- Add ability to automatically recover in case of unavailable DWD servers during init
- Add functions get_all_bioweather_cells, get_all_pollenflight_cells and get_all_weatherwarning_cells to retrieve dictionaries containing all available cells

## 1.1.0 (2024-03-18)
### Added
- DwdBioWeatherAPI
- DwdPollenFlightAPI

## 1.0.8 (2024-03-08)
### Changed
- Update minimum required Python version to 3.11
- Remove usage of ciso8601
- Update minimum required versions for requests and urllib3
- Remove query for unavailable layer dwd:Warnungen_See
- Add timeout to request.get()

## 1.0.7 (2023-06-03)
### Changed
- Update urllib3 requirement

## 1.0.6 (2022-09-30)
### Changed
- Add option to use a GPS location for the object creation that's used to retrieve the warncell ID

## 1.0.5 (2022-01-23)
### Changed
- Revert changes done in 1.0.4

## 1.0.4 (2021-06-06)
### Changed
- Warncell ID handling due to changes in DWD api

## 1.0.3 (2020-09-26)
### Added
- Urgency attribute added to warning dictionary
### Changed
- Divison criteria between current and expected warnings changed from time to urgency attribute

## 1.0.2 (2020-04-25)
### Added
- Input validation
- Flake8 and pydocstyle conformity

## 1.0.1 (2020-04-20)
### Fixed
- DwdWeatherWarningsAPI: Exception handling when input data is None
- README.md: Typo

## 1.0.0 (2020-04-19)
### Added
- DwdWeatherWarningsAPI