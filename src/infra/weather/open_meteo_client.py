from __future__ import annotations

from datetime import date

import requests


class WeatherClient:
    def __init__(self, timeout_seconds: int = 15):
        self._timeout_seconds = timeout_seconds

    def geocode_city(self, city: str, country_code: str = "ES") -> dict:
        params = {
            "name": city,
            "count": 1,
            "language": "es",
            "format": "json",
            "country": country_code,
        }
        response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params=params,
            timeout=self._timeout_seconds,
        )
        response.raise_for_status()

        payload = response.json()
        results = payload.get("results") or []
        if not results:
            raise ValueError(f"No encontré la ciudad '{city}'.")

        first = results[0]
        return {
            "name": first.get("name", city),
            "admin1": first.get("admin1", ""),
            "country": first.get("country", ""),
            "latitude": first["latitude"],
            "longitude": first["longitude"],
            "timezone": first.get("timezone", "auto"),
        }

    def get_daily_weather(self, latitude: float, longitude: float, target_date: date) -> dict:
        date_str = target_date.isoformat()
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum",
            "timezone": "auto",
            "start_date": date_str,
            "end_date": date_str,
        }
        response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params=params,
            timeout=self._timeout_seconds,
        )
        response.raise_for_status()

        payload = response.json()
        daily = payload.get("daily") or {}

        dates = daily.get("time") or []
        if not dates:
            raise ValueError(
                "No hay datos meteorológicos disponibles para esa fecha.")

        return {
            "date": dates[0],
            "weather_code": (daily.get("weather_code") or [None])[0],
            "temp_max": (daily.get("temperature_2m_max") or [None])[0],
            "temp_min": (daily.get("temperature_2m_min") or [None])[0],
            "precipitation_sum": (daily.get("precipitation_sum") or [None])[0],
        }


def weather_code_to_spanish_description(weather_code: int | None) -> str:
    mapping = {
        0: "despejado",
        1: "mayormente despejado",
        2: "parcialmente nuboso",
        3: "cubierto",
        45: "niebla",
        48: "niebla con cencellada",
        51: "llovizna ligera",
        53: "llovizna moderada",
        55: "llovizna intensa",
        61: "lluvia ligera",
        63: "lluvia moderada",
        65: "lluvia intensa",
        71: "nieve ligera",
        73: "nieve moderada",
        75: "nieve intensa",
        80: "chubascos ligeros",
        81: "chubascos moderados",
        82: "chubascos intensos",
        95: "tormenta",
    }
    return mapping.get(weather_code, "condiciones variables")
