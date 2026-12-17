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

