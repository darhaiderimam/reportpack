from __future__ import annotations

from typing import Any

from app.csv.parser import MetricRow


class KpiCalculator:
    """Pure KPI math for period and campaign-level performance."""

    def enrich(self, metrics: dict[str, float]) -> dict[str, float | None]:
        spend = metrics["spend"]
        impressions = metrics["impressions"]
        clicks = metrics["clicks"]
        conversions = metrics["conversions"]
        revenue = metrics["revenue"]

        return {
            "spend": spend,
            "impressions": impressions,
            "clicks": clicks,
            "conversions": conversions,
            "revenue": revenue,
            "ctr": (clicks / impressions) * 100 if impressions > 0 else None,
            "cpc": spend / clicks if clicks > 0 else None,
            "cpa": spend / conversions if conversions > 0 else None,
            "roas": revenue / spend if spend > 0 else None,
        }

    def by_campaign(self, rows: list[MetricRow] | list[dict[str, Any]]) -> list[dict[str, Any]]:
        bucket: dict[str, dict[str, float | str]] = {}
        for row in rows:
            data = row.as_dict() if isinstance(row, MetricRow) else row
            name = str(data["campaign"])
            if name not in bucket:
                bucket[name] = {
                    "campaign": name,
                    "spend": 0.0,
                    "impressions": 0.0,
                    "clicks": 0.0,
                    "conversions": 0.0,
                    "revenue": 0.0,
                }
            bucket[name]["spend"] = float(bucket[name]["spend"]) + float(data["spend"])
            bucket[name]["impressions"] = float(bucket[name]["impressions"]) + float(
                data["impressions"]
            )
            bucket[name]["clicks"] = float(bucket[name]["clicks"]) + float(data["clicks"])
            bucket[name]["conversions"] = float(bucket[name]["conversions"]) + float(
                data["conversions"]
            )
            bucket[name]["revenue"] = float(bucket[name]["revenue"]) + float(data["revenue"])

        out: list[dict[str, Any]] = []
        for metrics in bucket.values():
            enriched = self.enrich(
                {
                    "spend": float(metrics["spend"]),
                    "impressions": float(metrics["impressions"]),
                    "clicks": float(metrics["clicks"]),
                    "conversions": float(metrics["conversions"]),
                    "revenue": float(metrics["revenue"]),
                }
            )
            enriched["campaign"] = metrics["campaign"]
            out.append(enriched)

        out.sort(key=lambda item: float(item["spend"]), reverse=True)
        return out

    def totals(self, rows: list[MetricRow] | list[dict[str, Any]]) -> dict[str, float | None]:
        total = {
            "spend": 0.0,
            "impressions": 0.0,
            "clicks": 0.0,
            "conversions": 0.0,
            "revenue": 0.0,
        }
        for row in rows:
            data = row.as_dict() if isinstance(row, MetricRow) else row
            total["spend"] += float(data["spend"])
            total["impressions"] += float(data["impressions"])
            total["clicks"] += float(data["clicks"])
            total["conversions"] += float(data["conversions"])
            total["revenue"] += float(data["revenue"])
        return self.enrich(total)
