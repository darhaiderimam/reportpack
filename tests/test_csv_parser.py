from __future__ import annotations

from pathlib import Path

import pytest

from app.csv.parser import CsvParser


def test_parses_sample_meta_export(sample_csv: Path) -> None:
    parsed = CsvParser().parse_file(sample_csv)
    assert len(parsed.rows) == 7
    assert parsed.rows[0].campaign == "Prospecting — Broad"
    assert parsed.rows[0].spend == pytest.approx(1250.40)
    assert parsed.rows[0].conversions == pytest.approx(38.0)
    assert parsed.rows[0].revenue == pytest.approx(9120.0)


def test_rejects_missing_columns(tmp_path: Path) -> None:
    path = tmp_path / "bad.csv"
    path.write_text("Foo,Bar\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Missing required columns"):
        CsvParser().parse_file(path)
