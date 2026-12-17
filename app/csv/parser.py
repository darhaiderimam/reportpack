from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, TextIO

from app.csv.header_mapper import HeaderMapper


@dataclass(frozen=True)
class MetricRow:
    campaign: str
    spend: float
    impressions: float
    clicks: float
    conversions: float
    revenue: float

    def as_dict(self) -> dict[str, float | str]:
        return {
            "campaign": self.campaign,
            "spend": self.spend,
            "impressions": self.impressions,
            "clicks": self.clicks,
            "conversions": self.conversions,
            "revenue": self.revenue,
        }


@dataclass(frozen=True)
class ParsedCsv:
    mapping: dict[str, int]
    rows: list[MetricRow]
    headers: list[str]


class CsvParser:
    """Reads a performance CSV into normalized row objects."""

    def __init__(self, mapper: HeaderMapper | None = None) -> None:
        self.mapper = mapper or HeaderMapper()

    def parse_file(self, path: str | Path) -> ParsedCsv:
        path = Path(path)
        if not path.is_file():
            raise ValueError("CSV file is not readable.")
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            return self.parse_text(handle)

    def parse_bytes(self, data: bytes) -> ParsedCsv:
        text = data.decode("utf-8-sig")
        return self.parse_text(io.StringIO(text))

    def parse_upload(self, upload: BinaryIO) -> ParsedCsv:
        raw = upload.read()
        if isinstance(raw, str):
            raw = raw.encode("utf-8")
        return self.parse_bytes(raw)

    def parse_text(self, handle: TextIO) -> ParsedCsv:
        reader = csv.reader(handle)
        try:
            headers = next(reader)
        except StopIteration as exc:
            raise ValueError("CSV is empty or missing a header row.") from exc

        headers = [h.strip() for h in headers]
        if not headers or all(h == "" for h in headers):
            raise ValueError("CSV is empty or missing a header row.")

        mapping = self.mapper.map(headers)
        missing = self.mapper.missing_required(mapping)
        if missing:
            raise ValueError(
                "Missing required columns: "
                + ", ".join(missing)
                + ". Found: "
                + ", ".join(headers)
            )

        rows: list[MetricRow] = []
        for data in reader:
            if self._is_blank_row(data):
                continue

            campaign = str(data[mapping[HeaderMapper.FIELD_CAMPAIGN]] if mapping[HeaderMapper.FIELD_CAMPAIGN] < len(data) else "").strip()
            if campaign == "" or campaign.lower() == "total":
                continue

            def cell(field: str, default: float = 0.0) -> float:
                if field not in mapping:
                    return default
                idx = mapping[field]
                if idx >= len(data):
                    return default
                return self._to_float(data[idx])

            rows.append(
                MetricRow(
                    campaign=campaign,
                    spend=cell(HeaderMapper.FIELD_SPEND),
                    impressions=cell(HeaderMapper.FIELD_IMPRESSIONS),
                    clicks=cell(HeaderMapper.FIELD_CLICKS),
                    conversions=cell(HeaderMapper.FIELD_CONVERSIONS),
                    revenue=cell(HeaderMapper.FIELD_REVENUE),
                )
            )

        if not rows:
            raise ValueError("CSV contained no data rows.")

        return ParsedCsv(mapping=mapping, rows=rows, headers=headers)

    @staticmethod
    def _is_blank_row(data: list[str]) -> bool:
        return all(str(cell).strip() == "" for cell in data)

    @staticmethod
    def _to_float(value: object) -> float:
        if isinstance(value, (int, float)):
            return float(value)

        raw = str(value).strip()
        if raw == "" or raw == "-":
            return 0.0

        raw = raw.replace(",", "")
        raw = re.sub(r"[^0-9.\-]", "", raw) or "0"
        try:
            return float(raw)
        except ValueError:
            return 0.0
