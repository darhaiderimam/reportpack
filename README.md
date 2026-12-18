# ReportPack

[![CI](https://github.com/darhaiderimam/reportpack/actions/workflows/ci.yml/badge.svg)](https://github.com/darhaiderimam/reportpack/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Live Demo](https://img.shields.io/badge/Live_Demo-Vercel-black?logo=vercel&logoColor=white)](https://reportpack.vercel.app/)

Agency client reporting — **CSV in → packaged Markdown / HTML summary out**. Python + FastAPI.

Upload a Meta or Google Ads–style performance export, compute period KPIs and campaign rankings, optionally flag results against target CPA / ROAS, then download a Markdown brief or print the HTML page.

> **PDF:** ReportPack ships printable HTML (no PDF library). Open the HTML report and use your browser’s **Print → Save as PDF**.

## Live demo

**https://reportpack.vercel.app/**

![ReportPack screenshot](docs/screenshot.png)

## Features

- Flexible CSV header mapping (`Campaign`, `Amount spent`, `Cost`, `Link clicks`, `Purchases`, `Conv. value`, …)
- KPIs: spend, impressions, clicks, conversions, revenue, **CTR**, **CPC**, **CPA**, **ROAS**
- Top / bottom campaigns by ROAS, period totals, optional target flags
- Web UI + `POST /api/report` (multipart) JSON summary (includes Markdown body)
- OpenAPI docs at `/docs`
- Sample export: [`examples/sample_meta_export.csv`](examples/sample_meta_export.csv)

## Stack

| Piece | Choice |
| --- | --- |
| Runtime | Python 3.11+ (3.12 in Docker / CI) |
| API | FastAPI + Uvicorn |
| Templates | Jinja2 |
| Tests | pytest |
| CI | GitHub Actions |

Port: **8095**

## Deploy on Vercel

Import this GitHub repo in Vercel. Framework: **FastAPI** (auto-detected from `app/main.py`). No build command needed. CSV uploads are subject to Vercel’s request body size limit.

## Quick start (Docker)

```bash
docker compose up --build -d
```

Open [http://localhost:8095](http://localhost:8095).

Interactive API docs: [http://localhost:8095/docs](http://localhost:8095/docs).

Run tests:

```bash
docker compose run --rm api pytest -q
```

## Local Python (no Docker)

Requires Python 3.11+:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8095
pytest -q
```

## Web UI

1. Enter client name and period label.
2. Optionally set **target CPA** and/or **target ROAS**.
3. Upload a CSV (try the sample on the form).
4. Download Markdown, open printable HTML, or **Print / Save PDF**.

## API

```bash
curl -s -X POST http://localhost:8095/api/report \
  -F "csv=@examples/sample_meta_export.csv" \
  -F "client_label=Acme Co" \
  -F "period_label=Nov 1–30, 2026" \
  -F "target_cpa=40" \
  -F "target_roas=2.5"
```

Response includes `totals`, `top_campaigns`, `bottom_campaigns`, `flags`, and `markdown`.

## Project layout

```
app/              # FastAPI app + CSV/report packages
app/csv/          # Parser + header mapper
app/report/       # KPIs, builder, Markdown/HTML packaging
templates/        # Home UI + printable HTML report
static/           # CSS
examples/         # Sample Meta-style export
tests/            # pytest
```

## License

MIT © [darhaiderimam](https://github.com/darhaiderimam)
