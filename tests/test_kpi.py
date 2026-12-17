from __future__ import annotations

from app.csv.parser import MetricRow
from app.report.kpi import KpiCalculator


def test_enrich_computes_ratios() -> None:
    out = KpiCalculator().enrich(
        {
            "spend": 100.0,
            "impressions": 10000.0,
            "clicks": 200.0,
            "conversions": 10.0,
            "revenue": 400.0,
        }
    )
    assert out["ctr"] == 2.0
    assert out["cpc"] == 0.5
    assert out["cpa"] == 10.0
    assert out["roas"] == 4.0


def test_null_safe_when_denominators_zero() -> None:
    out = KpiCalculator().enrich(
        {
            "spend": 0.0,
            "impressions": 0.0,
            "clicks": 0.0,
            "conversions": 0.0,
            "revenue": 0.0,
        }
    )
    assert out["ctr"] is None
    assert out["cpc"] is None
    assert out["cpa"] is None
    assert out["roas"] is None


def test_aggregates_duplicate_campaign_names() -> None:
    campaigns = KpiCalculator().by_campaign(
        [
            MetricRow("A", 50, 1000, 10, 1, 20),
            MetricRow("A", 50, 1000, 10, 1, 20),
            MetricRow("B", 10, 100, 2, 0, 0),
        ]
    )
    assert len(campaigns) == 2
    assert campaigns[0]["campaign"] == "A"
    assert campaigns[0]["spend"] == 100.0
    assert campaigns[0]["conversions"] == 2.0
