from __future__ import annotations

import re
import sys
from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app import __version__
from app.paths import EXAMPLES_DIR, STATIC_DIR, TEMPLATES_DIR
from app.report import formatters as fmt
from app.report.service import ReportService
from app.report.targets import Targets
from app.report_store import get as get_report
from app.report_store import save as save_report

service = ReportService()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
templates.env.globals.update(
    {
        "money": fmt.money,
        "pct": fmt.pct,
        "roas": fmt.roas,
        "as_int": fmt.as_int,
        "num": fmt.num,
    }
)

app = FastAPI(
    title="ReportPack API",
    description=(
        "Agency client reporting — upload a Meta or Google Ads–style CSV and get "
        "period KPIs, campaign rankings, optional CPA/ROAS flags, plus Markdown and "
        "printable HTML. No LLM — deterministic packaging only."
    ),
    version=__version__,
    contact={"name": "darhaiderimam", "url": "https://github.com/darhaiderimam/reportpack"},
    license_info={"name": "MIT", "url": "https://opensource.org/licenses/MIT"},
)

app.add_middleware(
    SessionMiddleware,
    secret_key="reportpack-dev-session",
    same_site="lax",
)

if STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

if EXAMPLES_DIR.is_dir():
    app.mount("/examples", StaticFiles(directory=str(EXAMPLES_DIR)), name="examples")


def _looks_like_csv(name: str, data: bytes) -> bool:
    if name.lower().endswith(".csv"):
        return True
    sample = data[:512].decode("utf-8", errors="ignore")
    return "," in sample or ";" in sample


def _sanitize_filename(label: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", label).strip("-")
    return cleaned or "report"


@app.get("/api/health", tags=["health"])
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "reportpack",
        "version": __version__,
        "python": sys.version.split()[0],
    }


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "home.html",
        {"error": None, "result": None},
    )


@app.post("/report", response_class=HTMLResponse, include_in_schema=False)
async def web_report(
    request: Request,
    csv: UploadFile = File(...),
    client_label: Annotated[str, Form()] = "Client",
    period_label: Annotated[str, Form()] = "Reporting period",
    target_cpa: Annotated[str | None, Form()] = None,
    target_roas: Annotated[str | None, Form()] = None,
) -> HTMLResponse:
    try:
        data = await csv.read()
        if not data:
            raise ValueError("Please upload a CSV file.")
        if not _looks_like_csv(csv.filename or "", data):
            raise ValueError("Uploaded file must be a .csv export.")

        targets = Targets.from_input(target_cpa, target_roas)
        client = (client_label or "").strip() or "Client"
        period = (period_label or "").strip() or "Reporting period"
        pack = service.from_bytes(data, targets, client, period)

        # Full Markdown/HTML exceed cookie size limits — store server-side, keep token only.
        request.session["report_token"] = save_report(
            pack["markdown"], pack["html"], client
        )

        return templates.TemplateResponse(
            request,
            "home.html",
            {"error": None, "result": pack},
        )
    except ValueError as exc:
        return templates.TemplateResponse(
            request,
            "home.html",
            {"error": str(exc), "result": None},
            status_code=status.HTTP_400_BAD_REQUEST,
        )


@app.get("/download/markdown", include_in_schema=False)
async def download_markdown(request: Request) -> Response:
    stored = get_report(request.session.get("report_token"))
    if not stored or not isinstance(stored.get("markdown"), str) or not stored["markdown"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No report available to download. Generate one first.",
        )
    client = _sanitize_filename(str(stored.get("client") or "report"))
    return Response(
        content=stored["markdown"],
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{client}-report.md"'},
    )


@app.get("/report/print", response_class=HTMLResponse, include_in_schema=False)
async def print_report(request: Request) -> HTMLResponse:
    stored = get_report(request.session.get("report_token"))
    html = stored.get("html") if stored else None
    if not isinstance(html, str) or not html:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No report available to print. Generate one first.",
        )
    return HTMLResponse(content=html)


@app.post("/api/report", tags=["report"])
async def api_report(
    csv: UploadFile | None = File(None),
    file: UploadFile | None = File(None),
    client_label: Annotated[str, Form()] = "Client",
    period_label: Annotated[str, Form()] = "Reporting period",
    target_cpa: Annotated[str | None, Form()] = None,
    target_roas: Annotated[str | None, Form()] = None,
) -> JSONResponse:
    upload = csv or file
    if upload is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='multipart field "csv" (or "file") with a CSV is required',
        )

    data = await upload.read()
    if not data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='multipart field "csv" (or "file") with a CSV is required',
        )

    try:
        if not _looks_like_csv(upload.filename or "", data):
            raise ValueError("Uploaded file must be a .csv export.")
        targets = Targets.from_input(target_cpa, target_roas)
        client = (client_label or "").strip() or "Client"
        period = (period_label or "").strip() or "Reporting period"
        pack = service.from_bytes(data, targets, client, period)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return JSONResponse(pack["summary"])


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse | PlainTextResponse:
    wants_json = request.url.path.startswith("/api/") or "application/json" in (
        request.headers.get("accept") or ""
    )
    if wants_json:
        return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})
    return PlainTextResponse(str(exc.detail), status_code=exc.status_code)
