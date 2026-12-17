from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "reportpack"


def test_home_page(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "ReportPack" in response.text


def test_api_report(client: TestClient, sample_csv: Path) -> None:
    with sample_csv.open("rb") as handle:
        response = client.post(
            "/api/report",
            files={"csv": ("sample_meta_export.csv", handle, "text/csv")},
            data={
                "client_label": "Acme Co",
                "period_label": "Nov 1–30, 2026",
                "target_cpa": "40",
                "target_roas": "2.5",
            },
        )
    assert response.status_code == 200
    body = response.json()
    assert body["client_label"] == "Acme Co"
    assert "totals" in body
    assert "markdown" in body
    assert body["campaign_count"] == 7
    assert body["flags"]


def test_api_report_missing_file(client: TestClient) -> None:
    response = client.post("/api/report", data={"client_label": "Acme"})
    assert response.status_code == 400
    assert "error" in response.json()


def test_web_report_and_markdown_download(client: TestClient, sample_csv: Path) -> None:
    with sample_csv.open("rb") as handle:
        response = client.post(
            "/report",
            files={"csv": ("sample_meta_export.csv", handle, "text/csv")},
            data={"client_label": "Acme Co", "period_label": "Nov"},
        )
    assert response.status_code == 200
    assert "Acme Co" in response.text
    assert "Period totals" in response.text or "All campaigns" in response.text

    download = client.get("/download/markdown")
    assert download.status_code == 200
    assert "Acme Co — Performance Report" in download.text
