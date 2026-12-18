import flet as ft

try:
    from src.weather_service import WeatherService
except ImportError:
    from weather_service import WeatherService


def main(page: ft.Page):
    page.title = "Weather Forecast Explorer"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO

    service = WeatherService()

    # Pre-defined location presets
    presets = {
        "Newcastle, KZN (Default)": (-27.7580, 29.9318),
        "Johannesburg": (-26.2041, 28.0473),
        "Cape Town": (-33.9249, 18.4241),
        "Durban": (-29.8587, 31.0218),
        "London": (51.5074, -0.1278),
        "New York": (40.7128, -74.0060),
        "Tokyo": (35.6762, 139.6503),
        "Sydney": (-33.8688, 151.2093),
    }

    # Theme toggle handler
    def toggle_theme(e):
        if page.theme_mode == ft.ThemeMode.DARK:
            page.theme_mode = ft.ThemeMode.LIGHT
            theme_btn.icon = ft.Icons.DARK_MODE_OUTLINED
            theme_btn.tooltip = "Switch to Dark Mode"
        else:
            page.theme_mode = ft.ThemeMode.DARK
            theme_btn.icon = ft.Icons.LIGHT_MODE_OUTLINED
            theme_btn.tooltip = "Switch to Light Mode"
        page.update()

    theme_btn = ft.IconButton(
        icon=ft.Icons.LIGHT_MODE_OUTLINED,
        tooltip="Switch to Light Mode",
        on_click=toggle_theme,
    )

    page.appbar = ft.AppBar(
        leading=ft.Icon(ft.Icons.WB_SUNNY_ROUNDED, color=ft.Colors.AMBER_400),
        leading_width=40,
        title=ft.Text("Open-Meteo Weather Explorer", weight=ft.FontWeight.BOLD),
        center_title=False,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        actions=[theme_btn],
    )

    # Input controls
    lat_input = ft.TextField(
        label="Latitude",
        value="-27.758",
        width=160,
        keyboard_type=ft.KeyboardType.NUMBER,
    )
    lon_input = ft.TextField(
        label="Longitude",
        value="29.9318",
        width=160,
        keyboard_type=ft.KeyboardType.NUMBER,
    )

    days_dropdown = ft.Dropdown(
        label="Forecast Days",
        value="7",
        width=150,
        options=[
            ft.dropdown.Option(key="1", text="1 Day (24 hrs)"),
            ft.dropdown.Option(key="3", text="3 Days (72 hrs)"),
            ft.dropdown.Option(key="7", text="7 Days (Week)"),
            ft.dropdown.Option(key="14", text="14 Days (2 Weeks)"),
        ],
    )

    def on_preset_change(e):
        preset_name = e.control.value if e and hasattr(e, 'control') else preset_dropdown.value
        if preset_name in presets:
            lat, lon = presets[preset_name]
            lat_input.value = str(lat)
            lon_input.value = str(lon)
            page.update()

    preset_dropdown = ft.Dropdown(
        label="Quick Presets",
        value="Newcastle, KZN (Default)",
        width=250,
        options=[ft.dropdown.Option(key=name, text=name) for name in presets.keys()],
        on_select=on_preset_change,
    )

    loading_indicator = ft.ProgressRing(width=24, height=24, visible=False)

    error_text = ft.Text(color=ft.Colors.RED_ACCENT_400, weight=ft.FontWeight.W_500)
    error_container = ft.Container(
        content=ft.Row([ft.Icon(ft.Icons.ERROR_OUTLINE, color=ft.Colors.RED_400), error_text]),
        bgcolor=ft.Colors.RED_900 if page.theme_mode == ft.ThemeMode.DARK else ft.Colors.RED_50,
        padding=12,
        border_radius=8,
        visible=False,
    )

    # Results Containers
    overview_row = ft.Row(wrap=True, spacing=16)
    daily_cards_row = ft.Row(wrap=True, spacing=12)
    hourly_table_container = ft.Column(spacing=10)

    results_section = ft.Column(
        controls=[
            ft.Text("Forecast Overview", size=20, weight=ft.FontWeight.BOLD),
            overview_row,
            ft.Divider(height=24),
            ft.Text("Daily Highlights", size=18, weight=ft.FontWeight.W_600),
            daily_cards_row,
            ft.Divider(height=24),
            ft.Text("Hourly Breakdown", size=18, weight=ft.FontWeight.W_600),
            hourly_table_container,
        ],
        visible=False,
    )

    def create_stat_card(title: str, value: str, subtitle: str, icon: int, color: str):
        return ft.Card(
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            [
                                ft.Icon(icon, color=color, size=28),
                                ft.Text(title, size=14, color=ft.Colors.ON_SURFACE_VARIANT),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Text(value, size=26, weight=ft.FontWeight.BOLD),
                        ft.Text(subtitle, size=12, color=ft.Colors.OUTLINE),
                    ],
                    spacing=6,
                ),
                padding=16,
                width=240,
            ),
            elevation=2,
        )

    def render_weather_data(data: dict):
        df = data["dataframe"]
        lat = data["latitude"]
        lon = data["longitude"]
        tz = data["timezone"]
        tz_abbr = data["timezone_abbreviation"]
        elevation = data["elevation"]
        cur_temp = data["current_temperature"]
        min_temp = data["min_temperature"]
        max_temp = data["max_temperature"]
        avg_temp = data["avg_temperature"]

        # 1. Overview cards
        lat_dir = "S" if lat < 0 else "N"
        lon_dir = "W" if lon < 0 else "E"
        coord_str = f"{abs(lat):.3f}°{lat_dir}, {abs(lon):.3f}°{lon_dir}"

        overview_row.controls = [
            create_stat_card(
                "Current Temperature",
                f"{cur_temp:.1f}°C",
                f"Range: {min_temp:.1f}°C - {max_temp:.1f}°C",
                ft.Icons.THERMOSTAT,
                ft.Colors.ORANGE_400,
            ),
            create_stat_card(
                "Feels Like",
                f"{data['apparent_temperature']:.1f}°C" if data.get("apparent_temperature") is not None else "—",
                "Perceived temperature",
                ft.Icons.DEVICE_THERMOSTAT,
                ft.Colors.DEEP_ORANGE_300,
            ),
            create_stat_card(
                "Humidity",
                f"{data['current_humidity']:.0f}%" if data.get("current_humidity") is not None else "—",
                "Current relative humidity",
                ft.Icons.WATER_DROP,
                ft.Colors.CYAN_400,
            ),
            create_stat_card(
                "Wind Speed",
                f"{data['wind_speed_10m']:.1f} km/h" if data.get("wind_speed_10m") is not None else "—",
                "At 10 metres",
                ft.Icons.AIR,
                ft.Colors.LIGHT_BLUE_400,
            ),
            create_stat_card(
                "Average Temp",
                f"{avg_temp:.1f}°C",
                f"Calculated over {len(df)} hours",
                ft.Icons.AC_UNIT if avg_temp < 15 else ft.Icons.WB_SUNNY,
                ft.Colors.LIGHT_BLUE_400 if avg_temp < 15 else ft.Colors.AMBER_400,
            ),
            create_stat_card(
                "Location & Elevation",
                f"{elevation:.0f} m asl",
                coord_str,
                ft.Icons.TERRAIN,
                ft.Colors.GREEN_400,
            ),
            create_stat_card(
                "Timezone",
                f"{tz_abbr}",
                f"{tz} (UTC{'+' if data['utc_offset_seconds'] >= 0 else ''}{data['utc_offset_seconds'] // 3600}h)",
                ft.Icons.ACCESS_TIME,
                ft.Colors.PURPLE_400,
            ),
        ]

        # 2. Daily breakdown cards
        df["day"] = df["date"].dt.strftime("%a, %b %d")
        daily_groups = df.groupby("day", sort=False)

        daily_cards = []
        for day_label, group in daily_groups:
            d_min = group["temperature_2m"].min()
            d_max = group["temperature_2m"].max()
            d_precip = group["precipitation_probability"].max() if "precipitation_probability" in group else 0

            daily_cards.append(
                ft.Card(
                    content=ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text(day_label, weight=ft.FontWeight.BOLD, size=15),
                                ft.Divider(height=10),
                                ft.Row(
                                    [
                                        ft.Icon(ft.Icons.ARROW_UPWARD, color=ft.Colors.RED_400, size=16),
                                        ft.Text(f"{d_max:.1f}°C", weight=ft.FontWeight.W_600),
                                    ],
                                    spacing=4,
                                ),
                                ft.Row(
                                    [
                                        ft.Icon(ft.Icons.ARROW_DOWNWARD, color=ft.Colors.BLUE_400, size=16),
                                        ft.Text(f"{d_min:.1f}°C", color=ft.Colors.ON_SURFACE_VARIANT),
                                    ],
                                    spacing=4,
                                ),
                                ft.Row(
                                    [
                                        ft.Icon(ft.Icons.WATER_DROP, color=ft.Colors.CYAN_400, size=16),
                                        ft.Text(f"{d_precip:.0f}% rain", size=12),
                                    ],
                                    spacing=4,
                                ),
                            ],
                            spacing=6,
                        ),
                        padding=12,
                        width=150,
                    ),
                    elevation=1,
                )
            )
        daily_cards_row.controls = daily_cards

        # 3. Hourly table (show initial slice or scrollable rows)
        table_rows = []
        # Limit rows displayed in table for crisp UI responsiveness (first 48 rows)
        display_df = df.head(48)
        for _, row in display_df.iterrows():
            temp = row["temperature_2m"]
            humidity = row.get("relative_humidity_2m", 0)
            precip = row.get("precipitation_probability", 0)

            # Temp text color indicator
            temp_color = ft.Colors.RED_400 if temp > 25 else (ft.Colors.LIGHT_BLUE_300 if temp < 15 else ft.Colors.ON_SURFACE)

            table_rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(row["date"].strftime("%Y-%m-%d %H:%M"))),
                        ft.DataCell(ft.Text(f"{temp:.1f} °C", color=temp_color, weight=ft.FontWeight.W_600)),
                        ft.DataCell(ft.Text(f"{humidity:.0f} %")),
                        ft.DataCell(ft.Text(f"{precip:.0f} %")),
                    ]
                )
            )

        data_table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Date & Time", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Temperature", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Humidity", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Rain Chance", weight=ft.FontWeight.BOLD)),
            ],
            rows=table_rows,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=8,
            heading_row_color=ft.Colors.SURFACE_CONTAINER_HIGH,
        )

        note_text = ft.Text(
            f"Showing the next {len(display_df)} hours of {len(df)} forecast hours.",
            size=12,
            color=ft.Colors.OUTLINE,
        )

        hourly_table_container.controls = [data_table, note_text]
        results_section.visible = True

    def fetch_weather_action(e=None):
        error_container.visible = False
        fetch_btn.disabled = True
        loading_indicator.visible = True
        page.update()

        try:
            lat = float(lat_input.value.strip())
            lon = float(lon_input.value.strip())
            days = int(days_dropdown.value)

            if not (-90.0 <= lat <= 90.0):
                raise ValueError("Latitude must be between -90 and 90 degrees.")
            if not (-180.0 <= lon <= 180.0):
                raise ValueError("Longitude must be between -180 and 180 degrees.")

            data = service.get_weather(latitude=lat, longitude=lon, forecast_days=days)
            render_weather_data(data)

        except ValueError as ve:
            error_text.value = f"Input Error: {ve}"
            error_container.visible = True
        except Exception as ex:
            error_text.value = f"Failed to fetch weather: {ex}"
            error_container.visible = True
        finally:
            fetch_btn.disabled = False
            loading_indicator.visible = False
            page.update()

    fetch_btn = ft.FilledButton(
        content=ft.Row([ft.Icon(ft.Icons.SEARCH), ft.Text("Fetch Forecast")]),
        on_click=fetch_weather_action,
    )

    controls_card = ft.Card(
        content=ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text("Location & Forecast Settings", size=16, weight=ft.FontWeight.BOLD),
                    ft.Row(
                        controls=[
                            preset_dropdown,
                            lat_input,
                            lon_input,
                            days_dropdown,
                            fetch_btn,
                            loading_indicator,
                        ],
                        wrap=True,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=12,
                    ),
                    error_container,
                ],
                spacing=14,
            ),
            padding=18,
        ),
        elevation=2,
    )

    page.add(
        controls_card,
        ft.Container(height=16),
        results_section,
    )

    # Initial auto-load with defaults
    fetch_weather_action()


def run_app():
    ft.run(main)


if __name__ == "__main__":
    run_app()

