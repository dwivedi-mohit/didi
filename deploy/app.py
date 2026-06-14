"""SIOP & E&O Reporting — Localhost Web App."""

import sqlite3
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI(title="SIOP & E&O Reporting", version="1.0.0")

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "warehouse" / "siop_warehouse.db"


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def q(query: str, params: tuple = ()) -> list:
    conn = db()
    try:
        rows = [dict(r) for r in conn.execute(query, params).fetchall()]
    finally:
        conn.close()
    return rows


def q1(query: str, params: tuple = ()) -> Optional[dict]:
    rows = q(query, params)
    return rows[0] if rows else None


def table_list() -> list:
    return q("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")


def fmt_num(n) -> str:
    if n is None:
        return "0"
    return f"{int(n):,}"


def fmt_pct(v) -> str:
    if v is None:
        return '<span class="n">N/A</span>'
    pct = v * 100
    color = "#22c55e" if pct > 80 else "#eab308" if pct > 50 else "#ef4444"
    return f'<span style="color:{color}">{pct:.1f}%</span>'


# ── HTML templates (inline, no Jinja) ──

HTML_HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:Georgia,'Times New Roman',Times,serif;background:#0f172a;color:#e2e8f0;min-height:100vh}}
.nav{{display:flex;align-items:center;gap:1.5rem;padding:0.75rem 2rem;background:#1e293b;border-bottom:1px solid #334155}}
.nav a{{color:#94a3b8;text-decoration:none;font-size:0.875rem}}
.nav a:hover{{color:#60a5fa}}
.nav .on{{color:#60a5fa;font-weight:600}}
.nav-l{{margin-left:auto;display:flex;align-items:center;gap:1rem}}
.dot{{display:inline-block;width:8px;height:8px;border-radius:50%;background:#22c55e;margin-right:0.375rem}}
.c{{max-width:1280px;margin:0 auto;padding:1.5rem 2rem}}
.h1{{font-size:1.5rem;font-weight:600;margin-bottom:0.25rem}}
.p{{color:#64748b;font-size:0.875rem;margin-bottom:1.5rem}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1rem;margin-bottom:1.5rem}}
.card{{background:#1e293b;border-radius:0.5rem;padding:1.25rem;border:1px solid #334155}}
.cl{{font-size:0.75rem;color:#64748b;text-transform:uppercase;letter-spacing:0.05em}}
.cv{{font-size:1.75rem;font-weight:700;margin-top:0.25rem}}
.cs{{font-size:0.75rem;color:#64748b;margin-top:0.125rem}}
.tw{{background:#1e293b;border-radius:0.5rem;border:1px solid #334155;overflow-x:auto;margin-bottom:1rem}}
table{{width:100%;border-collapse:collapse;font-size:0.8125rem}}
th{{background:#334155;padding:0.625rem 0.75rem;text-align:left;font-size:0.6875rem;text-transform:uppercase;color:#94a3b8;white-space:nowrap;letter-spacing:0.05em}}
td{{padding:0.5rem 0.75rem;border-top:1px solid #334155}}
tr:hover td{{background:#1a2332}}
.r{{text-align:right}}
.n{{color:#64748b;font-style:italic}}
.b{{display:inline-block;padding:0.375rem 0.75rem;border-radius:0.375rem;font-size:0.8125rem;font-weight:500;text-decoration:none;background:#3b82f6;color:#fff}}
.b:hover{{background:#2563eb}}
.bo{{background:transparent;color:#94a3b8;border:1px solid #475569;display:inline-block;padding:0.375rem 0.75rem;border-radius:0.375rem;font-size:0.8125rem;text-decoration:none}}
.bo:hover{{background:#334155}}
.bg{{display:flex;gap:0.5rem;flex-wrap:wrap;margin-bottom:1.5rem}}
.bdg{{display:inline-block;padding:0.125rem 0.5rem;border-radius:999px;font-size:0.6875rem;background:#1e3a5f;color:#93c5fd}}
.tl{{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:0.75rem}}
.tc{{background:#1e293b;border-radius:0.5rem;padding:1rem;border:1px solid #334155;display:flex;justify-content:space-between;align-items:center;text-decoration:none;color:#e2e8f0}}
.tc:hover{{border-color:#60a5fa}}
.tn{{font-weight:600;font-size:0.9375rem}}
.tr{{color:#94a3b8;font-size:0.8125rem}}
.ft{{text-align:center;padding:2rem 0;color:#475569;font-size:0.75rem}}
a{{color:#60a5fa;text-decoration:none}}
a:hover{{text-decoration:underline}}
</style>
</head>
<body>
<div class="nav">
  <a href="/" style="font-weight:700;color:#60a5fa">SIOP Reports</a>
  <a href="/" class="{h1}">Dashboard</a>
  <a href="/tables" class="{h2}">Tables</a>
  <a href="/kpis" class="{h3}">KPIs</a>
  <div class="nav-l">
    <span style="font-size:0.75rem;color:#64748b"><span class="dot"></span>Live</span>
    <a href="/docs" class="b">API</a>
  </div>
</div>
<div class="c">
"""

HTML_FOOT = """</div>
<div class="ft">SIOP & E&O Reporting Pipeline &mdash; Local Deployment</div>
</body></html>"""


def page(title: str, body: str, h1: str = "", h2: str = "", h3: str = "") -> str:
    return HTML_HEAD.format(title=title, h1=h1, h2=h2, h3=h3) + body + HTML_FOOT


# ── Routes ──


@app.get("/", response_class=HTMLResponse)
async def dashboard():
    if not DB_PATH.exists():
        body = '<div class="h1">No Database</div><div class="p">Run the pipeline first: python -m pipeline.run --all</div>'
        return page("Dashboard", body, h1="on")

    size_kb = DB_PATH.stat().st_size / 1024.0
    tables = table_list()
    total = 0
    cards = ""
    tl = ""
    for r in tables:
        cnt = q1(f"SELECT COUNT(*) as c FROM [{r['name']}]")
        n = cnt["c"] if cnt else 0
        total += n
        tl += f'<a href="/table/{r["name"]}" class="tc"><div><div class="tn">{r["name"]}</div><div class="tr">{fmt_num(n)} rows</div></div><span style="color:#64748b;font-size:0.75rem">→</span></a>'
    tnames = ", ".join(r["name"] for r in tables)

    cards = f"""
    <div class="grid">
      <div class="card"><div class="cl">Database</div><div class="cv" style="color:#22c55e">Online</div><div class="cs">{size_kb:.1f} KB</div></div>
      <div class="card"><div class="cl">Tables</div><div class="cv">{len(tables)}</div><div class="cs">{tnames}</div></div>
      <div class="card"><div class="cl">Total Rows</div><div class="cv">{fmt_num(total)}</div><div class="cs">across all tables</div></div>
      <div class="card"><div class="cl">Server</div><div class="cv" style="color:#60a5fa">localhost</div><div class="cs">port 8000</div></div>
    </div>
    """
    body = f'<div class="h1">Dashboard</div><div class="p">SIOP &amp; E&amp;O Reporting Pipeline</div>{cards}<div class="h1" style="font-size:1.125rem;margin-bottom:0.75rem">Tables</div><div class="tl">{tl}</div>'
    return page("Dashboard", body, h1="on")


@app.get("/tables", response_class=HTMLResponse)
async def tables_page():
    tables = table_list()
    tl = ""
    for r in tables:
        cnt = q1(f"SELECT COUNT(*) as c FROM [{r['name']}]")
        n = cnt["c"] if cnt else 0
        tl += f'<a href="/table/{r["name"]}" class="tc"><div><div class="tn">{r["name"]}</div><div class="tr">{fmt_num(n)} rows</div></div><span style="color:#64748b;font-size:0.75rem">→</span></a>'
    body = f'<div class="h1">All Tables</div><div class="p">{len(tables)} tables in warehouse</div><div class="tl">{tl}</div>'
    return page("Tables", body, h2="on")


@app.get("/table/{name}", response_class=HTMLResponse)
async def table_page(name: str, limit: int = Query(50, ge=1, le=5000), offset: int = Query(0, ge=0)):
    rows = q(f"SELECT * FROM [{name}] LIMIT ? OFFSET ?", (limit, offset))
    cnt = q1(f"SELECT COUNT(*) as c FROM [{name}]")
    total = cnt["c"] if cnt else 0
    cols = list(rows[0].keys()) if rows else []

    h = "".join(f"<th>{c}</th>" for c in cols)
    trs = ""
    for i, row in enumerate(rows):
        trs += "<tr>"
        trs += f'<td style="color:#64748b;font-size:0.6875rem">{offset + i + 1}</td>'
        for c in cols:
            v = row[c]
            cls = "r" if any(s in c for s in ["Qty", "USD", "Forecast", "Accuracy", "Bias"]) else ""
            if v is None:
                trs += f'<td class="{cls}"><span class="n">NULL</span></td>'
            elif isinstance(v, float):
                trs += f'<td class="{cls}">{v:.2f}</td>'
            else:
                trs += f'<td class="{cls}">{v}</td>'
        trs += "</tr>"

    nav_btns = ""
    if total > limit:
        nav_btns += '<div style="text-align:center;color:#64748b;font-size:0.8125rem;margin-bottom:1rem">'
        nav_btns += f'Showing {len(rows)} of {fmt_num(total)} rows'
        if offset > 0:
            prev = max(0, offset - limit)
            nav_btns += f' &middot; <a href="/table/{name}?limit={limit}&offset={prev}">Previous</a>'
        if offset + limit < total:
            next_o = offset + limit
            nav_btns += f' &middot; <a href="/table/{name}?limit={limit}&offset={next_o}">Next</a>'
        nav_btns += "</div>"

    body = f"""
    <div class="h1">{name}</div>
    <div class="p">{fmt_num(total)} rows &middot; {len(cols)} columns</div>
    <div class="bg">
      <a href="/tables" class="bo">← All Tables</a>
      <a href="/table/{name}?limit=100" class="bo">100</a>
      <a href="/table/{name}?limit=500" class="bo">500</a>
    </div>
    {nav_btns}
    <div class="tw"><table><thead><tr><th>#</th>{h}</tr></thead><tbody>{trs}</tbody></table></div>
    """
    return page(f"{name}", body)


@app.get("/kpis", response_class=HTMLResponse)
async def kpis_page():
    try:
        rows = q("""
            SELECT ff.Period, ff.Country,
                   AVG(CASE WHEN fa.Actuals_Revenue_Qty > 0 THEN 1 - ABS(ff.Resultant_Revenue_Forecast - fa.Actuals_Revenue_Qty) / fa.Actuals_Revenue_Qty ELSE NULL END) as ra,
                   AVG(CASE WHEN fa.Actuals_Revenue_Qty > 0 THEN 1 - ABS(ff.Lag0_Revenue_Forecast - fa.Actuals_Revenue_Qty) / fa.Actuals_Revenue_Qty ELSE NULL END) as la,
                   COUNT(*) as fc
            FROM FactForecast ff JOIN FactActuals fa ON ff.Period=fa.Period AND ff.Item=fa.Item AND ff.Country=fa.Country
            GROUP BY ff.Period, ff.Country ORDER BY ff.Period LIMIT 200
        """)
    except Exception:
        rows = []

    trs = ""
    for r in rows:
        trend = "—"
        if r["ra"] is not None and r["la"] is not None:
            trend = '<span style="color:#22c55e">Improving</span>' if r["ra"] > r["la"] else '<span style="color:#ef4444">Declining</span>' if r["ra"] < r["la"] else '<span style="color:#94a3b8">Stable</span>'
        trs += f'<tr><td>{r["Period"]}</td><td><span class="bdg">{r["Country"]}</span></td><td class="r">{r["fc"]}</td><td class="r">{fmt_pct(r["ra"])}</td><td class="r">{fmt_pct(r["la"])}</td><td>{trend}</td></tr>'

    body = f"""
    <div class="h1">Forecast Accuracy KPIs</div>
    <div class="p">Resultant vs Lag0 accuracy by period and country</div>
    <div class="tw"><table><thead><tr><th>Period</th><th>Country</th><th class="r">Count</th><th class="r">Resultant</th><th class="r">Lag0</th><th>Trend</th></tr></thead><tbody>{trs}</tbody></table></div>
    """
    return page("Forecast KPIs", body, h3="on")


# ── JSON API ──


@app.get("/api/status")
async def api_status():
    exists = DB_PATH.exists()
    size = DB_PATH.stat().st_size if exists else 0
    tables = [r["name"] for r in table_list()] if exists else []
    return {"database_exists": exists, "size_bytes": size, "size_mb": round(size / 1024 / 1024, 2), "tables": tables, "table_count": len(tables)}


@app.get("/api/tables")
async def api_tables():
    out = []
    for r in table_list():
        cnt = q1(f"SELECT COUNT(*) as c FROM [{r['name']}]")
        out.append({"name": r["name"], "row_count": cnt["c"] if cnt else 0})
    return out


@app.get("/api/table/{name}")
async def api_table(name: str, limit: int = Query(100, ge=1, le=5000), offset: int = Query(0, ge=0)):
    rows = q(f"SELECT * FROM [{name}] LIMIT ? OFFSET ?", (limit, offset))
    cnt = q1(f"SELECT COUNT(*) as c FROM [{name}]")
    total = cnt["c"] if cnt else 0
    return {"table": name, "total_rows": total, "offset": offset, "limit": limit, "rows": rows}


@app.get("/api/kpis/forecast-accuracy")
async def api_accuracy():
    try:
        return q("""
            SELECT ff.Period, ff.Country,
                   AVG(CASE WHEN fa.Actuals_Revenue_Qty > 0 THEN 1 - ABS(ff.Resultant_Revenue_Forecast - fa.Actuals_Revenue_Qty) / fa.Actuals_Revenue_Qty ELSE NULL END) as Resultant_Accuracy,
                   AVG(CASE WHEN fa.Actuals_Revenue_Qty > 0 THEN 1 - ABS(ff.Lag0_Revenue_Forecast - fa.Actuals_Revenue_Qty) / fa.Actuals_Revenue_Qty ELSE NULL END) as Lag0_Accuracy,
                   COUNT(*) as forecast_count
            FROM FactForecast ff JOIN FactActuals fa ON ff.Period=fa.Period AND ff.Item=fa.Item AND ff.Country=fa.Country
            GROUP BY ff.Period, ff.Country ORDER BY ff.Period LIMIT 500
        """)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=503)


@app.get("/api/dimensions")
async def api_dims():
    dims = {}
    for name in ["DimCountry", "DimPeriod", "DimItem", "DimAsOfPeriod"]:
        try:
            dims[name] = q(f"SELECT * FROM [{name}] LIMIT 100")
        except Exception:
            dims[name] = []
    return dims


if __name__ == "__main__":
    import uvicorn
    print("=" * 52)
    print("  SIOP & E&O Reporting — Localhost Server")
    print("  Dashboard:  http://localhost:8000")
    print("  Tables:     http://localhost:8000/tables")
    print("  KPIs:       http://localhost:8000/kpis")
    print("  API Docs:   http://localhost:8000/docs")
    print("=" * 52)
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
