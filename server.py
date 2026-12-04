"""
Astro Custos FastAPI Web Application Server
"""

import hashlib
import html
import os
from datetime import datetime, timezone
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional

from app_engine import calculate_chart, build_prediction_prompt
from ai_service import query_ai_model

app = FastAPI(title="Astro Custos — Six-Culture Verified Natal System", version="2.0.0")

# Mount static folder
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")


INDEXNOW_KEY = (os.environ.get("INDEXNOW_KEY") or "7c9e6679742540de944be07fc1f90ae7").strip()


def _get_base_url(request: Request) -> str:
    """Resolve canonical public origin from env override or incoming request headers."""
    configured = (os.environ.get("SITE_URL") or os.environ.get("PUBLIC_BASE_URL") or "").strip().rstrip("/")
    if configured:
        return configured
    proto = (request.headers.get("x-forwarded-proto") or request.url.scheme).split(",")[0].strip()
    host = (request.headers.get("x-forwarded-host") or request.headers.get("host") or request.url.netloc).split(",")[0].strip()
    return f"{proto}://{host}".rstrip("/")


def _get_lastmod_date() -> str:
    """Return actual last modification date (UTC) of primary files for accurate sitemap lastmod."""
    mtimes = [os.path.getmtime(p) for p in ("static/index.html", "server.py") if os.path.exists(p)]
    ts = max(mtimes) if mtimes else datetime.now(timezone.utc).timestamp()
    return datetime.fromtimestamp(ts, tz=timezone.utc).date().isoformat()


def _validated_response(
    request: Request,
    content: str,
    media_type: str,
    cache_control: str = "public, max-age=0, must-revalidate",
) -> Response:
    """Attach SHA-256 ETag and Cache-Control headers with 304 Not Modified support."""
    etag = f'"{hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]}"'
    headers = {"ETag": etag, "Cache-Control": cache_control}
    if request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers=headers)
    return Response(content=content, media_type=media_type, headers=headers)

class ChartRequest(BaseModel):
    birth_date: str
    birth_time: str
    latitude: float
    longitude: float
    gender: str = "male"
    birthplace_name: str = ""
    time_certainty: str = "exact"
    current_residence: Optional[str] = ""
    custom_tz_offset_hours: Optional[float] = None

class AIExplainRequest(BaseModel):
    provider: str
    api_key: Optional[str] = ""
    model: Optional[str] = ""
    custom_endpoint: Optional[str] = ""
    system_prompt: Optional[str] = None
    user_prompt: str
    dossier_text: Optional[str] = ""

@app.get("/", response_class=HTMLResponse)
async def serve_index(request: Request):
    base_url = _get_base_url(request)
    gsc_token = (os.environ.get("GOOGLE_SITE_VERIFICATION") or "").strip()
    gsc_meta = (
        f'<meta name="google-site-verification" content="{html.escape(gsc_token, quote=True)}">'
        if gsc_token
        else ""
    )
    with open("static/index.html", "r", encoding="utf-8") as f:
        content = f.read()
    content = content.replace("__SITE_URL__", base_url)
    content = content.replace("<!-- __GOOGLE_SITE_VERIFICATION__ -->", gsc_meta)
    return _validated_response(request, content, media_type="text/html; charset=utf-8")


@app.get("/robots.txt", response_class=PlainTextResponse)
async def serve_robots(request: Request):
    base_url = _get_base_url(request)
    lines = [
        "# Standard Search & AI Search Crawlers",
        "User-agent: Googlebot",
        "Allow: /",
        "",
        "User-agent: Bingbot",
        "Allow: /",
        "",
        "User-agent: OAI-SearchBot",
        "Allow: /",
        "",
        "User-agent: GPTBot",
        "Allow: /",
        "",
        "User-agent: ChatGPT-User",
        "Allow: /",
        "",
        "User-agent: PerplexityBot",
        "Allow: /",
        "",
        "User-agent: ClaudeBot",
        "Allow: /",
        "",
        "User-agent: Google-Extended",
        "Allow: /",
        "",
        "User-agent: Applebot-Extended",
        "Allow: /",
        "",
        "User-agent: *",
        "Allow: /",
        "Disallow: /api/",
        "",
        f"Sitemap: {base_url}/sitemap.xml",
    ]
    return _validated_response(
        request,
        "\n".join(lines) + "\n",
        media_type="text/plain; charset=utf-8",
        cache_control="public, max-age=3600",
    )


@app.get("/sitemap.xml")
async def serve_sitemap(request: Request):
    base_url = html.escape(_get_base_url(request), quote=True)
    lastmod_iso = _get_lastmod_date()
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{base_url}/</loc>
    <lastmod>{lastmod_iso}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
"""
    return _validated_response(
        request,
        xml,
        media_type="application/xml; charset=utf-8",
        cache_control="public, max-age=3600",
    )


@app.get("/llms.txt", response_class=PlainTextResponse)
async def serve_llms_txt(request: Request):
    base_url = _get_base_url(request)
    text = f"""# Astro Custos

> Deterministic six-culture natal chart calculator verified against Swiss Ephemeris and NASA JPL DE421, with an exportable AI prompt + dossier through 2035.

## Primary Page
- [Astro Custos Calculator & Overview]({base_url}/): Enter date, AM/PM time, certainty, gender, and birthplace coordinates to generate all six charts and a 9-domain convergence matrix.

## Calculated Traditions
- Jyotisha (Vedic Sidereal — Lahiri Ayanamsha, Nakshatras, Vimshottari Mahadasha & Antardasha)
- Western Hellenistic (Tropical Whole Sign houses, Day/Night Sect, Lots of Fortune & Spirit, Annual Profections)
- Chinese BaZi (Four Pillars of Destiny, Day Master, Ten Gods, Five Elements, 10-year Da Yun)
- Maya Calendar (Long Count, Tzolk'in, Haab' via GMT 584283 correlation)
- Tibetan Elemental / Jungtsi (60-year Rabjung cycle, Mewa, Parkha)
- Swiss Ephemeris & NASA JPL DE421 (Skyfield dual-engine astronomical verification)

## Key Properties
- No API key is required for chart computation, convergence scoring, or markdown/.txt dossier export.
- Optional Bring-Your-Own-Key AI integration supports Google Gemini, OpenAI, Anthropic Claude, Groq, OpenRouter, and custom OpenAI-compatible endpoints, stored strictly in browser localStorage.
"""
    return _validated_response(
        request,
        text,
        media_type="text/plain; charset=utf-8",
        cache_control="public, max-age=3600",
    )


@app.get(f"/{INDEXNOW_KEY}.txt", response_class=PlainTextResponse)
async def serve_indexnow_key():
    return PlainTextResponse(INDEXNOW_KEY)


@app.get("/favicon.ico")
async def serve_favicon():
    ico_path = os.path.join("static", "favicon.ico")
    if os.path.exists(ico_path):
        return FileResponse(ico_path, media_type="image/x-icon")
    favicon_path = os.path.join("static", "favicon.svg")
    if os.path.exists(favicon_path):
        return FileResponse(favicon_path, media_type="image/svg+xml")
    raise HTTPException(status_code=404, detail="Favicon not found")


@app.get("/google9a5985a01c9c40ce.html", response_class=PlainTextResponse)
async def serve_google_verification():
    return PlainTextResponse("google-site-verification: google9a5985a01c9c40ce.html")

@app.post("/api/calculate")
async def calculate_endpoint(req: ChartRequest):
    try:
        res = calculate_chart(
            birth_date=req.birth_date,
            birth_time=req.birth_time,
            latitude=req.latitude,
            longitude=req.longitude,
            gender=req.gender,
            birthplace_name=req.birthplace_name,
            time_certainty=req.time_certainty,
            current_residence=req.current_residence or "",
            custom_tz_offset_hours=req.custom_tz_offset_hours
        )
        return res
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Calculation error: {str(e)}")

@app.post("/api/ai/explain")
async def ai_explain_endpoint(req: AIExplainRequest):
    # Only require API key if not using local endpoint (which might not need one)
    if req.provider.lower() not in ["other", "custom"] and (not req.api_key or len(req.api_key.strip()) < 5):
        raise HTTPException(status_code=400, detail="A valid API Key is required for this provider. Please open AI Settings.")
    
    effective_system_prompt = req.system_prompt or build_prediction_prompt()
    raw_dossier = req.dossier_text or ""
    marker = "# SIX-CULTURE VERIFIED NATAL DOSSIER"
    if raw_dossier.lstrip().startswith("ROLE: You are a formatter") and marker in raw_dossier:
        raw_dossier = raw_dossier[raw_dossier.index(marker):]

    res = query_ai_model(
        provider=req.provider,
        api_key=req.api_key or "",
        model=req.model or "",
        system_prompt=effective_system_prompt,
        user_prompt=req.user_prompt,
        dossier_text=raw_dossier,
        custom_endpoint=req.custom_endpoint or ""
    )
    if "error" in res:
        raise HTTPException(status_code=400, detail=res["error"])
    return res

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    host = os.environ.get("HOST", "0.0.0.0" if os.environ.get("PORT") else "127.0.0.1")
    is_prod = bool(os.environ.get("PORT"))
    print("\n" + "=" * 60)
    print("✨ Astro Custos Web App is ready!")
    print(f"👉 Running on http://{host}:{port}")
    print("=" * 60 + "\n")
    uvicorn.run("server:app", host=host, port=port, reload=not is_prod)
