from __future__ import annotations

from datetime import date, datetime, timedelta


_WEEKDAY_MAP = {
    "lunes": 0,
    "martes": 1,
    "miercoles": 2,
    "miércoles": 2,
    "jueves": 3,
    "viernes": 4,
    "sabado": 5,
    "sábado": 5,
    "domingo": 6,
}


def resolve_target_date(date_expression: str | None, base_date: date | None = None) -> date:
    today = base_date or date.today()
    expr = (date_expression or "hoy").strip().lower()

    if expr in {"", "hoy", "ahora", "today"}:
        return today
    if expr in {"manana", "mañana", "tomorrow"}:
        return today + timedelta(days=1)
    if expr in {"pasado manana", "pasado mañana"}:
        return today + timedelta(days=2)
    if expr in {"ayer", "yesterday"}:
        return today - timedelta(days=1)

    if expr in _WEEKDAY_MAP:
        weekday = _WEEKDAY_MAP[expr]
        delta = (weekday - today.weekday()) % 7
        return today + timedelta(days=delta)

    if expr.startswith("proximo ") or expr.startswith("próximo "):
        weekday_name = expr.split(" ", 1)[1].strip()
        if weekday_name in _WEEKDAY_MAP:
            weekday = _WEEKDAY_MAP[weekday_name]
            delta = (weekday - today.weekday()) % 7
            if delta == 0:
                delta = 7
            return today + timedelta(days=delta)

    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(expr, fmt).date()
        except ValueError:
            continue

    raise ValueError(
        "No he podido interpretar la fecha. Usa por ejemplo: hoy, mañana, "
        "pasado mañana, lunes, próximo viernes, 2026-04-07 o 07/04/2026."
    )
