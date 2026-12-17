import datetime
from typing import Any, Dict, Optional
import openmeteo_requests
import pandas as pd
import requests_cache
from retry_requests import retry


class WeatherService:
    def __init__(self, cache_expire_after: int = 3600, retries: int = 5, backoff_factor: float = 0.2):
        self.cache_session = requests_cache.CachedSession('.cache', expire_after=cache_expire_after)
        self.retry_session = retry(self.cache_session, retries=retries, backoff_factor=backoff_factor)
        self.client = openmeteo_requests.Client(session=self.retry_session)
        self.url = "https://api.open-meteo.com/v1/forecast"

    def get_weather(
        self,
        latitude: float,
        longitude: float,
        forecast_days: int = 7,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Fetch forecast data for given coordinates.
        Supports forecast_days (1-16) or custom start_date and end_date (YYYY-MM-DD).
        """
        params: Dict[str, Any] = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": ["temperature_2m", "relative_humidity_2m", "precipitation_probability"],
            "timezone": "auto",
        }

        if start_date and end_date:
            params["start_date"] = start_date
            params["end_date"] = end_date
        else:
            params["forecast_days"] = min(max(1, forecast_days), 16)

        responses = self.client.weather_api(self.url, params=params)
        if not responses:
            raise ValueError(f"No response received from Open-Meteo for coordinates ({latitude}, {longitude})")

        response = responses[0]

        # Extract metadata safely with string decoding
        lat = response.Latitude()
        lon = response.Longitude()
        elevation = response.Elevation()
        tz_bytes = response.Timezone()
        tz_str = tz_bytes.decode("utf-8") if isinstance(tz_bytes, bytes) else str(tz_bytes)
        tz_abbr_bytes = response.TimezoneAbbreviation()
        tz_abbr = tz_abbr_bytes.decode("utf-8") if isinstance(tz_abbr_bytes, bytes) else str(tz_abbr_bytes)
        utc_offset_sec = response.UtcOffsetSeconds()

        # Extract hourly variables
        hourly = response.Hourly()
        if hourly is None:
            raise ValueError("Hourly weather data not present in API response.")

        num_vars = hourly.VariablesLength()
        hourly_dict: Dict[str, Any] = {}

        # Open-Meteo variable indices map to the requested hourly array
        for i in range(num_vars):
            var = hourly.Variables(i)
            # Match by order of params["hourly"]
            if i < len(params["hourly"]):
                var_name = params["hourly"][i]
            else:
                var_name = f"var_{i}"
            hourly_dict[var_name] = var.ValuesAsNumpy()

        # Build timestamps
        start_ts = hourly.Time()
        interval = hourly.Interval()
        count = len(next(iter(hourly_dict.values())))

        # Safe date range using periods=count to prevent any off-by-one mismatches
        date_series = pd.date_range(
            start=pd.to_datetime(start_ts, unit="s", utc=True),
            periods=count,
            freq=pd.Timedelta(seconds=interval),
        ).tz_convert(tz_str)

        df_data = {"date": date_series}
        df_data.update(hourly_dict)
        df = pd.DataFrame(df_data)

        # Compute summary stats
        temps = df["temperature_2m"]
        min_temp = float(temps.min())
        max_temp = float(temps.max())
        avg_temp = float(temps.mean())
        current_temp = float(temps.iloc[0]) if len(temps) > 0 else 0.0

        return {
            "latitude": lat,
            "longitude": lon,
            "elevation": elevation,
            "timezone": tz_str,
            "timezone_abbreviation": tz_abbr,
            "utc_offset_seconds": utc_offset_sec,
            "current_temperature": current_temp,
            "min_temperature": min_temp,
            "max_temperature": max_temp,
            "avg_temperature": avg_temp,
            "dataframe": df,
        }
