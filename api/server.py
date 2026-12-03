"""Kerf API — the ASGI entry point.

Composition root for the Kerf backend. It mirrors the sibling Taper
project's `api/server.py`: a thin platform shell that adds CORS + gzip, exposes
a service index at `/` (JSON for API clients, an HTML landing for browsers)
and includes the Kerf routes (so they appear in /docs).

Run:
    KERF_DATA=/path/to/web/data \
    uvicorn api.server:server --host 127.0.0.1 --port 8010 --workers 1
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, HTMLResponse

from api.main import app as kerf, search_contract

SERVICE_INDEX = {
    "service": "kerf-api",
    "operator": "SNTIQ — https://sntiq.com",
    "dataset": "https://github.com/SNTIQ-Team/kerf",
    "docs": "/docs",
    "endpoints": [
        "/health", "/version", "/stats", "/data-policy", "/feed",
        "/acts", "/acts/{id}", "/acts/{id}/archive",
        "/acts/{id}/history", "/acts/{id}/diff",
        "/acts/{id}/markdown", "/retrospective-history.sqlite",
        "/changes", "/changes.atom", "/acts/{id}/changes.atom",
        "/bavaria/migration-guidance", "/bavaria/migration-guidance/{document_id}",
        "/amending-acts/{document_id}",
        "/decisions", "/decisions/{id}", "/decision-passages", "/decisions/{id}/relations",
        "/decisions/{id}/passages/{passage_id}", "/decisions/{id}/source",
        "/rii/decisions", "/rii/decisions/{document}", "/rii/decisions/{document}/passages",
        "/rii/decisions/{document}/passages/{anchor}", "/rii/decisions/{document}/source",
        "/git", "/graph", "/hierarchy", "/eu-index",
        "/procedures/watched", "/amendment-fates", "/federal-history",
        "/official-states", "/verified-reconstructions",
        "/official-transition-reviews",
        "/search", "/digest", "/capabilities",
        "/acts/{id}/markdown.json",
        "/norms/resolve", "/norms/{id}/log", "/norms/{id}/at",
        "/norms/{id}/diff", "/norms/{id}/blame", "/norms/{id}/materials",
        "/materials", "/materials/fragments/{fragment_id}",
    ],
}

server = FastAPI(
    title="Kerf API",
    version="1.5",
    docs_url="/docs",
    redoc_url=None,
)

server.middleware("http")(search_contract)
server.add_middleware(GZipMiddleware, minimum_size=2048)

# CORS: allow all origins so any browser frontend can call the API
# (mirrors Taper's public, read-only data API).
server.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
    expose_headers=[
        "Content-Disposition",
        "X-Kerf-Snapshot",
        "X-Kerf-RII-Revision",
        "X-Kerf-Ignored-Arguments",
        "X-Kerf-Source-Sha256",
        "X-Kerf-Requested-Date",
        "X-Kerf-Resolved-Date",
        "X-Kerf-Head-Date",
        "X-Kerf-Exact",
        "X-Kerf-Archive-Status",
        "X-Kerf-Complete",
        "X-Kerf-Source-Exact",
        "X-Kerf-Verified-Reconstruction",
        "X-Kerf-Archive-Gaps",
        "X-Kerf-Missing-Transitions",
        "X-Kerf-Date-Basis",
        "X-Kerf-State-SHA256",
        "X-Kerf-Source-URL",
        "X-Kerf-Legal-Effect-Verified",
        "X-Kerf-Published-Date",
        "X-Kerf-Effective-Date",
        "X-Kerf-Review-ID",
        "X-Kerf-Procedure-ID",
        "X-Kerf-As-Of",
        "X-Kerf-Effective-From",
        "X-Kerf-Effective-To",
        "X-Kerf-Knowledge-From",
        "X-Kerf-Knowledge-To",
        "X-Kerf-Observed-Date",
        "X-Kerf-Text-Status",
        "X-Kerf-Date-Status",
        "X-Kerf-Verification",
        "X-Kerf-Verified-Through-Observed-Date",
    ],
    max_age=86400,
)


# Browser landing for GET / — one self-contained string, inline CSS only.
# All hrefs are RELATIVE (no leading slash): in production the app is proxied
# under /kerf/ with root_path stripping, so an absolute /acts would escape the
# prefix.
INDEX_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kerf API</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { background: #030304; color: #e7e9ee; -webkit-font-smoothing: antialiased;
         font: 15px/1.6 Inter, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
  main { max-width: 680px; margin: 0 auto; padding: 56px 24px 40px; }
  .accent { height: 3px; width: 72px; border-radius: 2px; margin-bottom: 26px;
            background: linear-gradient(90deg, #0033A0, #0052FF, #0072CE); }
  h1 { font-size: 30px; font-weight: 650; letter-spacing: -0.02em; color: #fff; }
  .tagline { margin: 10px 0 34px; color: #9aa3b2; max-width: 56ch; }
  table { width: 100%; border-collapse: collapse; }
  td { padding: 9px 12px 9px 0; vertical-align: top;
       border-bottom: 1px solid rgba(255,255,255,.07); }
  td.ep { white-space: nowrap; font-size: 13.5px;
          font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
  td.what { color: #9aa3b2; }
  a { color: #4d8dff; text-decoration: none; }
  a:hover { color: #7fabff; text-decoration: underline; }
  footer { margin-top: 36px; padding-top: 18px; font-size: 13.5px; color: #6b7280;
           border-top: 1px solid rgba(255,255,255,.07);
           display: flex; flex-wrap: wrap; align-items: center; justify-content: center;
           gap: 0.35rem 1.25rem; }
  footer .operator { flex-basis: 100%; text-align: center; }
  footer a { color: #9aa3b2; }
  @media (max-width: 480px) { main { padding: 36px 18px; } h1 { font-size: 24px; } }
</style>
</head>
<body>
<main>
  <div class="accent"></div>
  <div style="display:flex;align-items:center;gap:14px;">
    <img src="favicon.svg" width="40" height="40" alt="SNTIQ mark">
    <h1>Kerf API</h1>
  </div>
  <p class="tagline">Read German and EU law, compare available versions, and trace amendments and court citations to official sources.</p>
  <table>
    <tr><td class="ep"><a href="health">/health</a></td><td class="what">liveness + data-plane check</td></tr>
    <tr><td class="ep"><a href="version">/version</a></td><td class="what">dataset + build timestamp</td></tr>
    <tr><td class="ep"><a href="stats">/stats</a></td><td class="what">dashboard counts</td></tr>
    <tr><td class="ep"><a href="data-policy">/data-policy</a></td><td class="what">public source-policy and quarantine exclusions</td></tr>
    <tr><td class="ep"><a href="feed">/feed</a></td><td class="what">realtime event stream, newest first</td></tr>
    <tr><td class="ep"><a href="acts">/acts</a></td><td class="what">the act index (federal + Bavaria)</td></tr>
    <tr><td class="ep">/acts/{id}</td><td class="what">one full act — head, patches, versions, norms</td></tr>
    <tr><td class="ep">/acts/{id}/archive</td><td class="what">dated states + explicit archive coverage gaps</td></tr>
    <tr><td class="ep">/acts/{id}/history</td><td class="what">bitemporal legal-validity and knowledge-time assertions</td></tr>
    <tr><td class="ep">/acts/{id}/diff</td><td class="what">exact CAS state diff by legal date and knowledge time</td></tr>
    <tr><td class="ep">/acts/{id}/markdown</td><td class="what">full act or one §/Art. at a legal date as Markdown</td></tr>
    <tr><td class="ep"><a href="changes">/changes</a></td><td class="what">official BGBl amendment commands, dates and evidence</td></tr>
    <tr><td class="ep"><a href="changes.atom">/changes.atom</a></td><td class="what">global Atom monitor; per-act feeds live below /acts/{id}</td></tr>
    <tr><td class="ep">/amending-acts/{document_id}</td><td class="what">one change law grouped by article and affected acts</td></tr>
    <tr><td class="ep"><a href="retrospective-history.sqlite">/retrospective-history.sqlite</a></td><td class="what">portable bitemporal SQLite database</td></tr>
    <tr><td class="ep"><a href="decisions">/decisions</a></td><td class="what">court decisions (Rechtsprechung)</td></tr>
    <tr><td class="ep">/decisions/{id}</td><td class="what">one complete exported decision row</td></tr>
    <tr><td class="ep"><a href="git">/git</a></td><td class="what">Laws as Git — commits, open/closed branches and evidence-bound merges</td></tr>
    <tr><td class="ep"><a href="graph">/graph</a></td><td class="what">the QFS arena export</td></tr>
    <tr><td class="ep"><a href="hierarchy">/hierarchy</a></td><td class="what">jurisdiction tree (EU / Bund / Bayern / Länder)</td></tr>
    <tr><td class="ep"><a href="eu-index">/eu-index</a></td><td class="what">all in-force EU directives + basic regulations</td></tr>
    <tr><td class="ep"><a href="procedures/watched">/procedures/watched</a></td><td class="what">tracked DIP + EUR-Lex procedures and status history</td></tr>
    <tr><td class="ep"><a href="amendment-fates">/amendment-fates</a></td><td class="what">reviewed amendment chains + current-law checks</td></tr>
    <tr><td class="ep"><a href="federal-history">/federal-history</a></td><td class="what">official-only verified federal state and patch events</td></tr>
    <tr><td class="ep"><a href="official-states">/official-states</a></td><td class="what">exact GII retrieval observations + immutable state hashes</td></tr>
    <tr><td class="ep"><a href="verified-reconstructions">/verified-reconstructions</a></td><td class="what">complete replay-verified derived states (never source-exact)</td></tr>
    <tr><td class="ep"><a href="official-transition-reviews">/official-transition-reviews</a></td><td class="what">legal dates accepted by final BGBl + DIP review</td></tr>
    <tr><td class="ep"><a href="search?q=Ukraine">/search?q=</a></td><td class="what">ranked full-text search across acts + current norms (current text only)</td></tr>
    <tr><td class="ep"><a href="norms/de/bund/asylvfg_1992/para/29a/log">/norms/{id}/log</a></td><td class="what">one norm's versions with amendment and commencement evidence</td></tr>
    <tr><td class="ep"><a href="norms/de/bund/asylvfg_1992/para/29a/at?date=2026-09-28">/norms/{id}/at?date=</a></td><td class="what">the version valid on a date — or a typed "unresolved"</td></tr>
    <tr><td class="ep"><a href="norms/de/bund/asylvfg_1992/para/29a/diff?from=2026-07-06&amp;to=head">/norms/{id}/diff</a></td><td class="what">sentence-aware diff with Absatz/Satz/Nummer locators</td></tr>
    <tr><td class="ep"><a href="norms/de/bund/asylvfg_1992/para/29a/blame">/norms/{id}/blame</a></td><td class="what">per sentence: the version and amendment that introduced it</td></tr>
    <tr><td class="ep"><a href="materials?drucksache=19/13824&amp;role=gegenaeusserung_bundesregierung">/materials</a></td><td class="what">role-typed legislative material fragments (explains vs. mentions)</td></tr>
    <tr><td class="ep"><a href="capabilities">/capabilities</a></td><td class="what">machine-readable scope, temporal capabilities and statuses</td></tr>
    <tr><td class="ep"><a href="digest">/digest</a></td><td class="what">LLM digest of legislative activity (experimental)</td></tr>
  </table>
  <footer>
    <span class="operator"><a href="https://sntiq.com" aria-label="Operated by SNTIQ">SNTIQ</a></span>
    <a href="docs">Interactive docs</a>
    <a href="https://github.com/SNTIQ-Team/kerf">Dataset</a>
  </footer>
</main>
</body>
</html>
"""


@server.get("/")
def index(request: Request):
    """Service index — JSON for API clients, an HTML landing for browsers."""
    if "text/html" in request.headers.get("accept", ""):
        return HTMLResponse(INDEX_HTML)
    return SERVICE_INDEX


# The real SNTIQ mark (same file the website uses), served for the landing
# page header and the browser tab icon.
_MARK = Path(__file__).resolve().parent / "sntiq-mark.svg"


@server.get("/favicon.svg", include_in_schema=False)
@server.get("/favicon.ico", include_in_schema=False)
def favicon():
    return FileResponse(_MARK, media_type="image/svg+xml",
                        headers={"Cache-Control": "public, max-age=604800"})


# ---- included service -----------------------------------------------------
# Kerf currently ships a single service. Its routes are INCLUDED (not
# mounted) so they land in this app's OpenAPI schema — a mounted sub-app's
# routes are invisible to /docs, which used to show only "/" and "/health".
# The endpoint paths stay flat (/acts, /git, …) as documented; /health comes
# from api.main.

server.include_router(kerf.router)
