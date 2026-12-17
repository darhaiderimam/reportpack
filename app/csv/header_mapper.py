from __future__ import annotations

import re


class HeaderMapper:
    """Maps flexible Meta / Google Ads CSV headers onto canonical field names."""

    FIELD_CAMPAIGN = "campaign"
    FIELD_SPEND = "spend"
    FIELD_IMPRESSIONS = "impressions"
    FIELD_CLICKS = "clicks"
    FIELD_CONVERSIONS = "conversions"
    FIELD_REVENUE = "revenue"

    ALIASES: dict[str, list[str]] = {
        FIELD_CAMPAIGN: [
            "campaign",
            "campaign name",
            "ad set name",
            "adset name",
            "ad group",
            "ad group name",
        ],
        FIELD_SPEND: [
            "spend",
            "amount spent",
            "amount spent (usd)",
            "cost",
            "cost (usd)",
            "cost micros",
            "amount spent (pkr)",
            "amount spent (eur)",
            "amount spent (gbp)",
        ],
        FIELD_IMPRESSIONS: [
            "impressions",
            "impr.",
            "impr",
            "imps",
        ],
        FIELD_CLICKS: [
            "clicks",
            "link clicks",
            "inline link clicks",
            "all clicks",
            "unique clicks",
        ],
        FIELD_CONVERSIONS: [
            "conversions",
            "results",
            "purchases",
            "leads",
            "actions",
            "website purchases",
            "conv.",
        ],
        FIELD_REVENUE: [
            "revenue",
            "purchase value",
            "purchase roas (return on ad spend)",
            "conversion value",
            "conv. value",
            "total revenue",
            "value",
            "website purchase value",
        ],
    }

    PREFERRED_REVENUE = {
        "purchase value",
        "conversion value",
        "conv. value",
        "revenue",
        "total revenue",
        "website purchase value",
    }

    REQUIRED = (FIELD_CAMPAIGN, FIELD_SPEND, FIELD_IMPRESSIONS, FIELD_CLICKS)

    def map(self, headers: list[str]) -> dict[str, int]:
        normalized = {index: self.normalize(header) for index, header in enumerate(headers)}
        mapping: dict[str, int] = {}

        for field, aliases in self.ALIASES.items():
            for index, header in normalized.items():
                if header in aliases:
                    mapping[field] = index
                    break

        # Prefer purchase-value style revenue over ROAS ratio columns if both match.
        if self.FIELD_REVENUE in mapping:
            rev_header = normalized.get(mapping[self.FIELD_REVENUE], "")
            if "roas" in rev_header:
                for index, header in normalized.items():
                    if header in self.PREFERRED_REVENUE:
                        mapping[self.FIELD_REVENUE] = index
                        break

        return mapping

    def missing_required(self, mapping: dict[str, int]) -> list[str]:
        return [field for field in self.REQUIRED if field not in mapping]

    @staticmethod
    def normalize(header: str) -> str:
        header = header.lower().strip()
        header = header.replace("_", " ").replace("-", " ")
        header = re.sub(r"\s+", " ", header)
        return header.strip()
