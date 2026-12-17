from __future__ import annotations

from app.report.markdown import MarkdownRenderer


def test_renders_tables() -> None:
    md = MarkdownRenderer().render(
        {
            "generated_at": "2026-12-17T00:00:00Z",
            "client_label": "Acme",
            "period_label": "Nov",
            "row_count": 2,
            "campaign_count": 1,
            "totals": {
                "spend": 100.0,
                "impressions": 1000.0,
                "clicks": 50.0,
                "conversions": 5.0,
                "revenue": 250.0,
                "ctr": 5.0,
                "cpc": 2.0,
                "cpa": 20.0,
                "roas": 2.5,
            },
            "targets": {"target_cpa": 25.0, "target_roas": None},
            "top_campaigns": [
                {
                    "campaign": "A",
                    "spend": 100.0,
                    "clicks": 50.0,
                    "conversions": 5.0,
                    "revenue": 250.0,
                    "ctr": 5.0,
                    "cpc": 2.0,
                    "cpa": 20.0,
                    "roas": 2.5,
                }
            ],
            "bottom_campaigns": [],
            "campaigns": [
                {
                    "campaign": "A",
                    "spend": 100.0,
                    "clicks": 50.0,
                    "conversions": 5.0,
                    "revenue": 250.0,
                    "ctr": 5.0,
                    "cpc": 2.0,
                    "cpa": 20.0,
                    "roas": 2.5,
                }
            ],
            "flags": [
                {
                    "campaign": "A",
                    "type": "under_cpa",
                    "message": "CPA 20.00 is at or under target 25.00",
                }
            ],
        }
    )

    assert "# Acme — Performance Report" in md
    assert "Target CPA" in md
    assert "| Campaign |" in md
    assert "Print the HTML view to PDF" in md
