import pytest
from src.weather_service import WeatherService


@pytest.fixture
def service():
    return WeatherService()


def test_weather_service_structure(service):
    # Tests a real query for 1 day (24 hours)
    result = service.get_weather(-27.758, 29.9318, forecast_days=1)
    
    assert "latitude" in result
    assert "longitude" in result
    assert "timezone" in result
    assert "dataframe" in result
    assert "current_temperature" in result
    assert "min_temperature" in result
    assert "max_temperature" in result
    assert "avg_temperature" in result

    df = result["dataframe"]
    assert len(df) == 24
    assert "temperature_2m" in df.columns
    assert "relative_humidity_2m" in df.columns
    assert "precipitation_probability" in df.columns
    assert result["min_temperature"] <= result["max_temperature"]


def test_forecast_days_bounds(service):
    # Should clamp days between 1 and 16
    result = service.get_weather(-27.758, 29.9318, forecast_days=0)
    assert len(result["dataframe"]) == 24  # clamped to 1 day


def test_ui_datatable_and_border(service):
    import flet as ft
    result = service.get_weather(-27.758, 29.9318, forecast_days=1)
    df = result["dataframe"]

    table_rows = []
    for _, row in df.head(5).iterrows():
        table_rows.append(
            ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(row["date"].strftime("%Y-%m-%d %H:%M"))),
                    ft.DataCell(ft.Text(f"{row['temperature_2m']:.1f} °C")),
                ]
            )
        )

    dt = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Date & Time")),
            ft.DataColumn(ft.Text("Temperature")),
        ],
        rows=table_rows,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        border_radius=8,
        heading_row_color=ft.Colors.SURFACE_CONTAINER_HIGH,
    )
    assert len(dt.rows) == 5
    assert dt.border is not None


@pytest.mark.parametrize(
    ("latitude", "longitude", "message"),
    [
        (91, 0, "Latitude"),
        (-91, 0, "Latitude"),
        (0, 181, "Longitude"),
        (0, -181, "Longitude"),
    ],
)
def test_invalid_coordinates_are_rejected_before_request(service, monkeypatch, latitude, longitude, message):
    def unexpected_request(*args, **kwargs):
        pytest.fail("The API must not be called for invalid coordinates.")

    monkeypatch.setattr(service.client, "weather_api", unexpected_request)

    with pytest.raises(ValueError, match=message):
        service.get_weather(latitude, longitude)


def test_date_range_requires_both_dates(service, monkeypatch):
    def unexpected_request(*args, **kwargs):
        pytest.fail("The API must not be called for an incomplete date range.")

    monkeypatch.setattr(service.client, "weather_api", unexpected_request)

    with pytest.raises(ValueError, match="Both start_date and end_date"):
        service.get_weather(-27.758, 29.9318, start_date="2026-12-01")


def test_invalid_date_format_is_rejected(service, monkeypatch):
    def unexpected_request(*args, **kwargs):
        pytest.fail("The API must not be called for invalid dates.")

    monkeypatch.setattr(service.client, "weather_api", unexpected_request)

    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        service.get_weather(
            -27.758, 29.9318,
            start_date="01-12-2026",
            end_date="2026-12-02",
        )


def test_end_date_cannot_precede_start_date(service, monkeypatch):
    def unexpected_request(*args, **kwargs):
        pytest.fail("The API must not be called for a reversed date range.")

    monkeypatch.setattr(service.client, "weather_api", unexpected_request)

    with pytest.raises(ValueError, match="on or after"):
        service.get_weather(
            -27.758, 29.9318,
            start_date="2026-12-03",
            end_date="2026-12-02",
        )
