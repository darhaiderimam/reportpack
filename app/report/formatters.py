from __future__ import annotations


def money(value: float | None) -> str:
    if value is None:
        return "—"
    return f"${value:,.2f}"


def pct(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:.2f}%"


def roas(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:.2f}x"


def as_int(value: float | int | None) -> str:
    if value is None:
        return "—"
    return f"{float(value):,.0f}"


def num(value: float | int | None) -> str:
    if value is None:
        return "—"
    number = float(value)
    if abs(number - round(number)) < 0.001:
        return f"{number:,.0f}"
    return f"{number:,.2f}"
