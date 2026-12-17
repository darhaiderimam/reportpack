from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.csv.parser import MetricRow
from app.report.kpi import KpiCalculator
from app.report.targets import Targets


class ReportBuilder:
    """Assembles a full client report payload from parsed CSV rows and optional targets."""

    def __init__(self, kpi: KpiCalculator | None = None, top_n: int = 5) -> None:
        self.kpi = kpi or KpiCalculator()
        self.top_n = top_n

    def build(
        self,
        rows: list[MetricRow] | list[dict[str, Any]],
        targets: Targets | None = None,
        client_label: str = "Client",
        period_label: str = "Reporting period",
    ) -> dict[str, Any]:
        targets = targets or Targets()
        campaigns = self.kpi.by_campaign(rows)
        totals = self.kpi.totals(rows)

        ranked = sorted(
            campaigns,
            key=lambda c: c["roas"] if c["roas"] is not None else float("-inf"),
            reverse=True,
        )
        with_roas = [c for c in ranked if c["roas"] is not None and float(c["spend"]) > 0]
        top = with_roas[: self.top_n]
        bottom = list(reversed(with_roas))[: self.top_n]

        return {
            "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "client_label": client_label,
            "period_label": period_label,
            "totals": totals,
            "campaigns": campaigns,
            "top_campaigns": top,
            "bottom_campaigns": bottom,
            "flags": self._flag_campaigns(campaigns, targets),
            "targets": {
                "target_cpa": targets.target_cpa,
                "target_roas": targets.target_roas,
            },
            "row_count": len(rows),
            "campaign_count": len(campaigns),
        }

    def _flag_campaigns(
        self, campaigns: list[dict[str, Any]], targets: Targets
    ) -> list[dict[str, str]]:
        flags: list[dict[str, str]] = []

        for campaign in campaigns:
            name = str(campaign["campaign"])
            cpa = campaign.get("cpa")
            roas = campaign.get("roas")

            if targets.target_cpa is not None and isinstance(cpa, (int, float)):
                if cpa > targets.target_cpa:
                    flags.append(
                        {
                            "campaign": name,
                            "type": "over_cpa",
                            "message": (
                                f"CPA {cpa:.2f} is above target {targets.target_cpa:.2f}"
                            ),
                        }
                    )
                else:
                    flags.append(
                        {
                            "campaign": name,
                            "type": "under_cpa",
                            "message": (
                                f"CPA {cpa:.2f} is at or under target {targets.target_cpa:.2f}"
                            ),
                        }
                    )

            if targets.target_roas is not None and isinstance(roas, (int, float)):
                if roas < targets.target_roas:
                    flags.append(
                        {
                            "campaign": name,
                            "type": "under_roas",
                            "message": (
                                f"ROAS {roas:.2f}x is below target {targets.target_roas:.2f}x"
                            ),
                        }
                    )
                else:
                    flags.append(
                        {
                            "campaign": name,
                            "type": "over_roas",
                            "message": (
                                f"ROAS {roas:.2f}x meets or exceeds target "
                                f"{targets.target_roas:.2f}x"
                            ),
                        }
                    )

        return flags
