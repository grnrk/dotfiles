#!/usr/bin/env python3
"""Waybar weather module using Open-Meteo's free geocoding and forecast APIs."""

import argparse
import json
import urllib.error
import urllib.parse
import urllib.request


CONDITIONS = {
    0: ("Clear sky", "☀️", "🌙"),
    1: ("Mainly clear", "🌤️", "🌙"),
    2: ("Partly cloudy", "⛅", "☁️"),
    3: ("Overcast", "☁️", "☁️"),
    45: ("Fog", "🌫️", "🌫️"),
    48: ("Rime fog", "🌫️", "🌫️"),
    51: ("Light drizzle", "🌦️", "🌦️"),
    53: ("Drizzle", "🌧️", "🌧️"),
    55: ("Dense drizzle", "🌧️", "🌧️"),
    56: ("Light freezing drizzle", "🌧️", "🌧️"),
    57: ("Dense freezing drizzle", "🌧️", "🌧️"),
    61: ("Light rain", "🌦️", "🌧️"),
    63: ("Rain", "🌧️", "🌧️"),
    65: ("Heavy rain", "🌧️", "🌧️"),
    66: ("Light freezing rain", "🌧️", "🌧️"),
    67: ("Heavy freezing rain", "🌧️", "🌧️"),
    71: ("Light snow", "🌨️", "🌨️"),
    73: ("Snow", "🌨️", "🌨️"),
    75: ("Heavy snow", "❄️", "❄️"),
    77: ("Snow grains", "❄️", "❄️"),
    80: ("Light rain showers", "🌦️", "🌦️"),
    81: ("Rain showers", "🌧️", "🌧️"),
    82: ("Heavy rain showers", "🌧️", "🌧️"),
    85: ("Light snow showers", "🌨️", "🌨️"),
    86: ("Heavy snow showers", "❄️", "❄️"),
    95: ("Thunderstorm", "⛈️", "⛈️"),
    96: ("Thunderstorm with light hail", "⛈️", "⛈️"),
    99: ("Thunderstorm with heavy hail", "⛈️", "⛈️"),
}


class WeatherError(Exception):
    """A usable weather result could not be retrieved."""


def fetch_json(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "Waybar weather module"}
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        result = json.load(response)
    if not isinstance(result, dict):
        raise WeatherError("The weather service returned an unexpected response.")
    return result


def get_weather(location):
    query = urllib.parse.urlencode(
        {"name": location, "count": 1, "language": "en", "format": "json"}
    )
    geocoding = fetch_json(
        f"https://geocoding-api.open-meteo.com/v1/search?{query}"
    )
    results = geocoding.get("results", [])
    if not results:
        raise WeatherError(f"Location not found: {location}")

    place = results[0]
    query = urllib.parse.urlencode(
        {
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,weather_code,is_day",
            "timezone": "auto",
        }
    )
    forecast = fetch_json(f"https://api.open-meteo.com/v1/forecast?{query}")
    current = forecast["current"]
    code = int(current["weather_code"])
    condition, day_icon, night_icon = CONDITIONS.get(
        code, ("Unknown conditions", "🌡️", "🌡️")
    )
    icon = day_icon if current["is_day"] else night_icon
    temperature = round(float(current["temperature_2m"]))

    #parts = [place.get("name"), place.get("admin1"), place.get("country")]
    #display_location = ", ".join(
    #    dict.fromkeys(part for part in parts if part)
    #)
    display_location = place.get("name")
    return {
        "text": f"{icon}  {display_location}  {temperature}°C",
        "tooltip": (
            f"{display_location}\n{condition}\nTemperature: {temperature}°C"
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--location", default="Lund, Sweden")
    args = parser.parse_args()

    try:
        output = get_weather(args.location)
    except (
        OSError,
        TimeoutError,
        urllib.error.URLError,
        json.JSONDecodeError,
        KeyError,
        TypeError,
        ValueError,
        WeatherError,
    ) as error:
        output = {
            "text": "Weather unavailable",
            "tooltip": f"Weather unavailable: {error}",
        }
    print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()
