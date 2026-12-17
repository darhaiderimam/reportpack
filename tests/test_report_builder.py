from __future__ import annotations

from app.csv.parser import MetricRow
from app.report.builder import ReportBuilder
from app.report.targets import Targets


def test_builds_totals_top_bottom_and_flags() -> None:
    rows = [
        MetricRow("Winner", 100, 10000, 200, 20, 500),
        MetricRow("Loser", 100, 8000, 100, 2, 50),
        MetricRow("Mid", 80, 9000, 150, 8, 200),
    ]
    report = ReportBuilder(top_n=2).build(
        rows,
        Targets(target_cpa=20.0, target_roas=2.0),
        "Acme",
        "Q4",
    )

    assert report["client_label"] == "Acme"
    assert report["totals"]["spend"] == 280.0
    assert len(report["campaigns"]) == 3
    assert report["top_campaigns"][0]["campaign"] == "Winner"
    assert report["bottom_campaigns"][0]["campaign"] == "Loser"

    types = {flag["type"] for flag in report["flags"]}
    assert "over_cpa" in types
    assert "under_roas" in types
    assert "under_cpa" in types
    assert "over_roas" in types
