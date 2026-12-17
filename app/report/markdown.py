from __future__ import annotations

from typing import Any

from app.report import formatters as fmt


class MarkdownRenderer:
    def render(self, report: dict[str, Any]) -> str:
        totals = report["totals"]
        lines: list[str] = [
            f"# {self._escape(str(report['client_label']))} — Performance Report",
            "",
            f"**Period:** {self._escape(str(report['period_label']))}",
            f"**Generated:** {self._escape(str(report['generated_at']))} (UTC)",
            (
                f"**Campaigns:** {int(report['campaign_count'])} · "
                f"**Rows ingested:** {int(report['row_count'])}"
            ),
            "",
            "## Period totals",
            "",
            "| Metric | Value |",
            "| --- | ---: |",
            f"| Spend | {fmt.money(totals['spend'])} |",
            f"| Impressions | {fmt.as_int(totals['impressions'])} |",
            f"| Clicks | {fmt.as_int(totals['clicks'])} |",
            f"| Conversions | {fmt.num(totals['conversions'])} |",
            f"| Revenue | {fmt.money(totals['revenue'])} |",
            f"| CTR | {fmt.pct(totals['ctr'])} |",
            f"| CPC | {fmt.money(totals['cpc'])} |",
            f"| CPA | {fmt.money(totals['cpa'])} |",
            f"| ROAS | {fmt.roas(totals['roas'])} |",
            "",
        ]

        targets = report["targets"]
        if targets["target_cpa"] is not None or targets["target_roas"] is not None:
            lines.extend(["## Targets", ""])
            if targets["target_cpa"] is not None:
                lines.append(f"- Target CPA: {fmt.money(targets['target_cpa'])}")
            if targets["target_roas"] is not None:
                lines.append(f"- Target ROAS: {fmt.roas(targets['target_roas'])}")
            lines.append("")

        lines.extend(["## Top campaigns (by ROAS)", ""])
        lines.extend(self._campaign_table(report["top_campaigns"]))
        lines.append("")

        lines.extend(["## Bottom campaigns (by ROAS)", ""])
        lines.extend(self._campaign_table(report["bottom_campaigns"]))
        lines.append("")

        if report["flags"]:
            lines.extend(["## Target flags", ""])
            for flag in report["flags"]:
                icon = "⚠" if flag["type"] in {"over_cpa", "under_roas"} else "✓"
                lines.append(
                    f"- {icon} **{self._escape(str(flag['campaign']))}** — "
                    f"{self._escape(str(flag['message']))}"
                )
            lines.append("")

        lines.extend(["## All campaigns", ""])
        lines.extend(self._campaign_table(report["campaigns"]))
        lines.extend(
            [
                "",
                "---",
                "_Packaged by ReportPack · Print the HTML view to PDF from your browser if needed._",
                "",
            ]
        )
        return "\n".join(lines)

    def _campaign_table(self, campaigns: list[dict[str, Any]]) -> list[str]:
        if not campaigns:
            return ["_No campaigns to display._"]

        lines = [
            "| Campaign | Spend | Clicks | Conv. | Revenue | CTR | CPC | CPA | ROAS |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for campaign in campaigns:
            lines.append(
                "| {name} | {spend} | {clicks} | {conv} | {rev} | {ctr} | {cpc} | {cpa} | {roas} |".format(
                    name=self._escape(str(campaign["campaign"])),
                    spend=fmt.money(campaign["spend"]),
                    clicks=fmt.as_int(campaign["clicks"]),
                    conv=fmt.num(campaign["conversions"]),
                    rev=fmt.money(campaign["revenue"]),
                    ctr=fmt.pct(campaign.get("ctr")),
                    cpc=fmt.money(campaign.get("cpc")),
                    cpa=fmt.money(campaign.get("cpa")),
                    roas=fmt.roas(campaign.get("roas")),
                )
            )
        return lines

    @staticmethod
    def _escape(value: str) -> str:
        return value.replace("|", "\\|").replace("\n", " ").replace("\r", "")
