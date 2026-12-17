# Weather Forecast Explorer (LearnApis)

A cross-platform desktop weather application built with [Flet](https://flet.dev/) and powered by the [Open-Meteo API](https://open-meteo.com/).

The application features local caching, exponential retry strategies, multi-day forecasting, dark/light theme switching, and hourly weather breakdowns.

---

## Features

- **Desktop GUI**: Clean, responsive interface built with Flutter-backed Flet controls.
- **Theme Support**: One-click toggle between Dark and Light themes.
- **Location Presets & Custom Coordinates**:
  - Pre-configured locations (e.g. Newcastle KZN, Johannesburg, Cape Town, London, New York, Tokyo, Sydney).
  - Manual input for arbitrary Latitude and Longitude.
- **Flexible Forecast Spans**: Choose between 1 day (24 hrs), 3 days (72 hrs), 7 days, or 14 days.
- **Key Weather Metrics**:
  - Real-time and range metrics (Current Temp, Calculated Min/Max/Average).
  - Geographic info (Resolved coordinates, Elevation in meters above sea level).
  - Timezone information with UTC offset.
- **Daily Highlights**: Summary cards showing daily high/low temperatures and maximum precipitation probability.
- **Hourly Data Breakdown**: Scrollable data table with color-coded temperature alerts, relative humidity, and rain probabilities.
- **Reliable Networking & Caching**:
  - Cached API sessions via `requests-cache` to minimize duplicate queries and rate limits.
  - Resilient HTTP requests with exponential backoff using `retry-requests`.

---

## Project Structure

```text
LearnApis/
├── .gitignore              # Ignores local SQLite caches, virtualenv, and build artifacts
├── pyproject.toml          # Project configuration, dependencies, and CLI script entrypoint
├── README.md               # Project documentation
├── src/
│   ├── __init__.py         # Package marker
│   ├── main.py             # Flet desktop application and UI components
│   └── weather_service.py  # Open-Meteo API client, caching, and data processing
└── tests/
    └── test_weather_service.py # Pytest test suite for service and UI components
```

---

## Prerequisites

- **Python**: `>= 3.12` (tested with Python 3.15)
- **Package Manager**: [uv](https://docs.astral.sh/uv/) (recommended) or standard `pip`

---

## Getting Started

### 1. Clone the repository

```bash
cd LearnApis
```

### 2. Install dependencies

Using `uv`:
```bash
uv sync
```

Alternatively using standard `pip`:
```bash
pip install -e .
```

---

## Running the Application

### Option A: Using `uv run`

Launch the desktop app directly:
```bash
uv run python src/main.py
```

Or via the installed CLI entry point:
```bash
uv run learnapis
```

### Option B: Using active virtual environment

```bash
python src/main.py
```

---

## Running Tests

Automated tests are written with `pytest` and test API response parsing, boundaries, and UI table structures:

```bash
uv run pytest
```

---

## Dependencies

- **[flet](https://pypi.org/project/flet/)**: Python UI framework for desktop, web, and mobile.
- **[openmeteo-requests](https://pypi.org/project/openmeteo-requests/)**: Open-Meteo API client using FlatBuffers.
- **[pandas](https://pypi.org/project/pandas/)**: Tabular data manipulation and datetime series indexing.
- **[requests-cache](https://pypi.org/project/requests-cache/)**: Persistent SQLite caching for API calls.
- **[retry-requests](https://pypi.org/project/retry-requests/)**: Automatic retry logic with backoff for HTTP requests.
- **[pytest](https://pypi.org/project/pytest/)**: Test runner and testing framework.

---

## License

This project is licensed under the MIT License.
