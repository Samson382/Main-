#!/usr/bin/env python3
"""
SMHI Weather Forecast for Alingsås, Sweden

Fetches weather forecast from SMHI Open Data API.
API docs: https://opendata.smhi.se/apidocs/metfcst/
"""

import json
import urllib.request
from datetime import datetime, timezone

# Alingsås coordinates
LAT = 57.9303
LON = 12.5335

SMHI_API_URL = (
    f"https://opendata-download-metfcst.smhi.se/api/category/pmp3g/version/2"
    f"/geotype/point/lon/{LON}/lat/{LAT}/data.json"
)

# Parameter descriptions from SMHI docs
PARAM_NAMES = {
    "msl":    "Air pressure (hPa)",
    "t":      "Temperature (°C)",
    "vis":    "Visibility (km)",
    "wd":     "Wind direction (°)",
    "ws":     "Wind speed (m/s)",
    "r":      "Relative humidity (%)",
    "tstm":   "Thunder probability (%)",
    "tcc_mean": "Total cloud cover (oktas 0-8)",
    "lcc_mean": "Low cloud cover (oktas 0-8)",
    "mcc_mean": "Medium cloud cover (oktas 0-8)",
    "hcc_mean": "High cloud cover (oktas 0-8)",
    "gust":   "Wind gust speed (m/s)",
    "pmin":   "Min precipitation (mm/h)",
    "pmax":   "Max precipitation (mm/h)",
    "spp":    "Frozen precipitation fraction (%)",
    "pcat":   "Precipitation category",
    "pmean":  "Mean precipitation (mm/h)",
    "pmedian": "Median precipitation (mm/h)",
    "Wsymb2": "Weather symbol",
}

WEATHER_SYMBOLS = {
    1: "Clear sky",
    2: "Nearly clear sky",
    3: "Variable cloudiness",
    4: "Halfclear sky",
    5: "Cloudy sky",
    6: "Overcast",
    7: "Fog",
    8: "Light rain showers",
    9: "Moderate rain showers",
    10: "Heavy rain showers",
    11: "Thunderstorm",
    12: "Light sleet showers",
    13: "Moderate sleet showers",
    14: "Heavy sleet showers",
    15: "Light snow showers",
    16: "Moderate snow showers",
    17: "Heavy snow showers",
    18: "Light rain",
    19: "Moderate rain",
    20: "Heavy rain",
    21: "Thunder",
    22: "Light sleet",
    23: "Moderate sleet",
    24: "Heavy sleet",
    25: "Light snowfall",
    26: "Moderate snowfall",
    27: "Heavy snowfall",
}


def fetch_forecast():
    """Fetch forecast data from SMHI API."""
    print(f"Fetching SMHI forecast for Alingsås (lat={LAT}, lon={LON})...")
    print(f"URL: {SMHI_API_URL}\n")

    with urllib.request.urlopen(SMHI_API_URL, timeout=15) as response:
        data = json.loads(response.read().decode())

    return data


def parse_parameters(params_list):
    """Convert SMHI parameter list to a dict keyed by parameter name."""
    return {p["name"]: p["values"][0] for p in params_list}


def format_forecast(data, max_entries=24):
    """Print a formatted forecast table."""
    approved_time = data.get("approvedTime", "N/A")
    reference_time = data.get("referenceTime", "N/A")
    grid_lon = data["geometry"]["coordinates"][0][0]
    grid_lat = data["geometry"]["coordinates"][0][1]

    print(f"Forecast approved : {approved_time}")
    print(f"Reference time    : {reference_time}")
    print(f"Nearest grid point: lat={grid_lat}, lon={grid_lon}")
    print(f"Showing next {max_entries} hours\n")

    header = f"{'Time (UTC)':<22} {'Temp':>6} {'Wind':>8} {'Gust':>6} {'Humidity':>9} {'Rain':>7} {'Condition'}"
    print(header)
    print("-" * len(header))

    for entry in data["timeSeries"][:max_entries]:
        valid_time = entry["validTime"]
        params = parse_parameters(entry["parameters"])

        temp = params.get("t", "-")
        wind_speed = params.get("ws", "-")
        gust = params.get("gust", "-")
        humidity = params.get("r", "-")
        rain = params.get("pmean", "-")
        symbol_code = int(params.get("Wsymb2", 0))
        condition = WEATHER_SYMBOLS.get(symbol_code, f"Code {symbol_code}")

        print(
            f"{valid_time:<22} {temp:>5.1f}° {wind_speed:>6.1f}m/s {gust:>5.1f}m/s"
            f" {humidity:>7.0f}% {rain:>6.1f}mm  {condition}"
        )


def main():
    data = fetch_forecast()
    format_forecast(data)


if __name__ == "__main__":
    main()
