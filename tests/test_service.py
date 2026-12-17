from __future__ import annotations

from pathlib import Path

from app.report.service import ReportService
from app.report.targets import Targets


def test_packages_markdown_and_html(sample_csv: Path) -> None:
    pack = ReportService().from_file(
        sample_csv,
        Targets(target_cpa=40.0, target_roas=2.0),
        "Demo Client",
        "Sample period",
    )

    assert "Demo Client" in pack["markdown"]
    assert "Period totals" in pack["markdown"]
    assert "<!DOCTYPE html>" in pack["html"]
    assert pack["summary"]["client_label"] == "Demo Client"
    assert "totals" in pack["summary"]
    assert pack["summary"]["campaign_count"] > 0
    assert pack["summary"]["flags"]
