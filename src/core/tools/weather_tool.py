from __future__ import annotations

import json
from datetime import date

from src.infra.weather.open_meteo_client import (
    WeatherClient,
    weather_code_to_spanish_description,
)
from src.services.date_resolver import resolve_target_date


class WeatherTool:
    name = "get_weather"

    def __init__(self, weather_client: WeatherClient | None = None):
        self._weather_client = weather_client or WeatherClient()

    @property
    def definition(self) -> dict:
        return {
            "type": "function",
            "name": self.name,
            "description": (
                    "Devuelve el tiempo previsto para una ciudad y fecha. "
                    "Úsala cuando el usuario pregunte por clima, lluvia, viento o temperatura."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                        "city": {
                            "type": "string",
                            "description": "Ciudad de España. Ejemplos: Madrid, Valencia, Sevilla.",
                        },
                    "date_expression": {
                            "type": "string",
                            "description": (
                                    "Fecha indicada por el usuario. Puede ser 'hoy', "
                                "'mañana', 'pasado mañana', 'lunes' o una fecha concreta "
                                "como 2026-04-07 o 07/04/2026."
                            ),
                            },
                },
                "required": ["city"],
                "additionalProperties": False,
            },
        }

    def execute(self, arguments: dict) -> str:
        city = str(arguments.get("city", "")).strip()
        date_expression = arguments.get("date_expression")

        if not city:
            return json.dumps(
                {
                    "ok": False,
                    "error": "Debes indicar una ciudad.",
                },
                ensure_ascii=False,
            )

        try:
            target_date = resolve_target_date(
                str(date_expression) if date_expression else None)
            location = self._weather_client.geocode_city(
                city=city, country_code="ES")
            weather = self._weather_client.get_daily_weather(
                latitude=float(location["latitude"]),
                longitude=float(location["longitude"]),
                target_date=target_date,
            )
        except Exception as exc:
            return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)

        return json.dumps(
            {
                "ok": True,
                "provider": "open-meteo",
                "location": {
                            "name": location.get("name"),
                            "admin1": location.get("admin1"),
                            "country": location.get("country"),
                },
                "date": _human_date(target_date),
                "summary": weather_code_to_spanish_description(weather.get("weather_code")),
                "temperature": {
                    "max_c": weather.get("temp_max"),
                    "min_c": weather.get("temp_min"),
                },
                "precipitation_mm": weather.get("precipitation_sum"),
                "raw": weather,
            },
            ensure_ascii=False,
        )


def _human_date(d: date) -> str:
    return d.isoformat()
