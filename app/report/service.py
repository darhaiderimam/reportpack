from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi.templating import Jinja2Templates

from app.csv.parser import CsvParser, MetricRow
from app.paths import TEMPLATES_DIR
from app.report import formatters as fmt
from app.report.builder import ReportBuilder
from app.report.markdown import MarkdownRenderer
from app.report.targets import Targets


class ReportService:
    """Orchestrates CSV → KPIs → Markdown/HTML/JSON packaging."""

    def __init__(
        self,
        parser: CsvParser | None = None,
        builder: ReportBuilder | None = None,
        markdown: MarkdownRenderer | None = None,
        templates: Jinja2Templates | None = None,
    ) -> None:
        self.parser = parser or CsvParser()
        self.builder = builder or ReportBuilder()
        self.markdown = markdown or MarkdownRenderer()
        self.templates = templates or Jinja2Templates(directory=str(TEMPLATES_DIR))
        self.templates.env.globals.update(
            {
                "money": fmt.money,
                "pct": fmt.pct,
                "roas": fmt.roas,
                "as_int": fmt.as_int,
                "num": fmt.num,
            }
        )

    def from_file(
        self,
        csv_path: str | Path,
        targets: Targets | None = None,
        client_label: str = "Client",
        period_label: str = "Reporting period",
    ) -> dict[str, Any]:
        parsed = self.parser.parse_file(csv_path)
        return self.from_rows(parsed.rows, targets, client_label, period_label)

    def from_bytes(
        self,
        data: bytes,
        targets: Targets | None = None,
        client_label: str = "Client",
        period_label: str = "Reporting period",
    ) -> dict[str, Any]:
        parsed = self.parser.parse_bytes(data)
        return self.from_rows(parsed.rows, targets, client_label, period_label)

    def from_rows(
        self,
        rows: list[MetricRow],
        targets: Targets | None = None,
        client_label: str = "Client",
        period_label: str = "Reporting period",
    ) -> dict[str, Any]:
        targets = targets or Targets()
        report = self.builder.build(rows, targets, client_label, period_label)
        md = self.markdown.render(report)
        html = self.render_html(report)
        return {
            "report": report,
            "markdown": md,
            "html": html,
            "summary": self.to_api_summary(report, md),
        }

    def render_html(self, report: dict[str, Any]) -> str:
        template = self.templates.get_template("report.html")
        return template.render(report=report)

    def to_api_summary(
        self, report: dict[str, Any], markdown: str | None = None
    ) -> dict[str, Any]:
        md = markdown if markdown is not None else self.markdown.render(report)
        return {
            "generated_at": report["generated_at"],
            "client_label": report["client_label"],
            "period_label": report["period_label"],
            "row_count": report["row_count"],
            "campaign_count": report["campaign_count"],
            "totals": report["totals"],
            "targets": report["targets"],
            "top_campaigns": [
                {
                    "campaign": c["campaign"],
                    "spend": c["spend"],
                    "roas": c["roas"],
                    "cpa": c["cpa"],
                }
                for c in report["top_campaigns"]
            ],
            "bottom_campaigns": [
                {
                    "campaign": c["campaign"],
                    "spend": c["spend"],
                    "roas": c["roas"],
                    "cpa": c["cpa"],
                }
                for c in report["bottom_campaigns"]
            ],
            "flags": report["flags"],
            "markdown": md,
        }
