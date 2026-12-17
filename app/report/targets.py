from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Targets:
    target_cpa: float | None = None
    target_roas: float | None = None

    @classmethod
    def from_input(
        cls,
        cpa: str | float | None = None,
        roas: str | float | None = None,
    ) -> Targets:
        return cls(
            target_cpa=cls._parse_optional_float(cpa),
            target_roas=cls._parse_optional_float(roas),
        )

    @staticmethod
    def _parse_optional_float(value: str | float | None) -> float | None:
        if value is None:
            return None
        if isinstance(value, (int, float)):
            return float(value) if float(value) > 0 else None

        trimmed = str(value).strip()
        if trimmed == "":
            return None
        try:
            number = float(trimmed)
        except ValueError:
            return None
        return number if number > 0 else None
