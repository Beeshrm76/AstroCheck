# Astro Custos

**Astro Custos** is a local-first web app that calculates and cross-checks a birth chart across six traditional astrological and astronomical systems—without relying on AI to guess planetary positions.

First, deterministic Python and astronomical libraries (`pysweph` / Swiss Ephemeris, `skyfield` / JPL DE421, `lunar_python`, `convertdate`, and `timezonefinder`) compute every degree, house, pillar, and timing cycle in milliseconds. Then, if you want a written interpretation or forecast through **2035**, you can either copy the ready-to-use **Prompt + Dossier** into any external AI chat or connect your own API key inside the app.

---

## What Systems Are Calculated

1. **Jyotisha (Vedic Sidereal)** — Lahiri Ayanamsha, Lagna, Nakshatras, planetary dignities, and Vimshottari Mahadasha / Antardasha periods.
2. **Western Hellenistic** — Tropical Whole Sign houses, Day/Night Sect, Lots of Fortune & Spirit, major aspects, and Annual Profections.
3. **Chinese BaZi (Four Pillars of Destiny)** — Year, Month, Day, and Hour pillars, Day Master, Ten Gods, element balance, and 10-year Da Yun cycles.
4. **Maya Calendar** — Long Count, Tzolkʼin, and Haabʼ (GMT 584283 correlation).
5. **Tibetan Elemental (Jungtsi)** — 60-year Rabjung animal-element cycle, Mewa, and Parkha.
6. **NASA JPL DE421 Cross-Check** — Verifies Swiss Ephemeris planetary longitudes against JPL ephemeris data (`Skyfield`).

---

## Quick Start (Run Locally)

### Prerequisites
- **Python 3.11 or newer**
- **Git**

### 1. Clone the repository
```bash
git clone https://github.com/BeeShrm76/AstroCustos.git
cd AstroCustos
```

### 2. Create and activate a virtual environment (recommended)

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Start the app
```bash
python server.py
```

### 5. Open in your browser
Open either address below:
- **http://127.0.0.1:8000**
- **http://localhost:8000**

---

## How to Use Astro Custos

### 1. Calculate a Chart
1. Enter **Date of Birth** (`YYYY/MM/DD`), **Time of Birth** (`AM` / `PM`), **Time Certainty**, and **Gender**.
2. Type a **Birthplace** (or click **Lookup Online**) to auto-fill **Latitude (`N`/`S`)** and **Longitude (`E`/`W`)**, or enter coordinates directly.
3. Click **Calculate Six-Culture Chart**.

### 2. Explore the Results Tabs
- **9-Domain Convergence** — Shows cross-system agreement (`STRONG`, `MODERATE`, `WEAK`) across 9 life areas (vitality, career, wealth, partnership, home, creativity, health, education, and worldview).
- **AI Dossier & Download** — Preview the complete markdown dossier, click **Copy Prompt + Dossier** to paste directly into ChatGPT, Claude, Gemini, or DeepSeek, or download it as `.MD` / `.TXT`. Includes computed cycles and transits through **2035**.
- **Ask Live AI** — Ask custom questions or run the built-in 4-section 2035 report directly inside the browser using your own API key. Responses can be copied (**Copy Text Format**) or exported as a styled PDF (**Download PDF Format**).
- **Six Traditions Hub** — View full tables for Jyotisha, Western Hellenistic, BaZi Four Pillars, Maya Calendar, Tibetan Jungtsi, and the Swiss Ephemeris vs. JPL DE421 verification table.
- **Chronology & Timing** — Inspect your current Mahadasha/Antardasha, BaZi 10-year Da Yun schedule, and Hellenistic Annual Profection clock, or click **Generate with AI** for a synthesized past-and-future reading with PDF export.

### 3. Optional: Connect Your Own AI Provider
You do **not** need an API key to calculate charts, view tables, or export dossiers.

If you want to use **Ask Live AI** or **Generate with AI** inside the app:
1. Click **AI Configuration** in the top-right header.
2. Pick a provider—selecting a provider automatically sets its recommended Model ID (and shows quick preset buttons):
   - **Google Gemini** (default: `gemini-3.8-flash`)
   - **OpenAI** (default: `gpt-6.2-sol`)
   - **Anthropic Claude** (default: `claude-sonnet-5-5`)
   - **Groq** (default: `openai/gpt-oss-120b`)
   - **OpenRouter** (default: `openrouter/auto`)
   - **Other (Specify)** — works with any OpenAI-compatible REST endpoint (e.g., DeepSeek, Ollama, Mistral, LM Studio, local vLLM)
3. Paste your API key and click **Save Settings**.

> **Privacy note:** API settings and keys are stored only in your browser's `localStorage` and are never written to any server database. Refreshing the page clears previous chart form entries and cached non-AI results while keeping your AI settings intact.

---

## Project Structure

```text
AstroCustos/
├── server.py           # FastAPI web server & API routes (/ , /api/calculate , /api/ai/explain)
├── app_engine.py       # Six-culture astronomical calculations, cycle ledger (2010–2035), dossier builder
├── ai_service.py       # Multi-provider AI API client (Gemini, OpenAI, Anthropic, Groq, OpenRouter, Custom)
├── static/
│   └── index.html      # Single-page web UI, PDF generator, and AI Settings modal
├── requirements.txt    # Python package dependencies
├── Dockerfile          # Container setup for Python 3.11 + port 8000
└── render.yaml         # Render deployment config
```

---

## Deploy with Docker or Cloud

### Docker
```bash
docker build -t astro-custos .
docker run -d -p 8000:8000 astro-custos
```
Then open `http://localhost:8000`.

### Render
1. Fork or push this repo to GitHub.
2. In [Render](https://render.com), create a **New Web Service** and select the repo.
3. Render automatically reads `render.yaml` (`pip install -r requirements.txt` and `uvicorn server:app --host 0.0.0.0 --port $PORT`).

---

## Troubleshooting

- **Browser says site cannot be reached on `0.0.0.0:8000`:** Open `http://127.0.0.1:8000` or `http://localhost:8000` instead.
- **`pip install` fails on macOS/Linux (`externally-managed-environment`):** Make sure you created and activated the virtual environment in Step 2 before running `pip install -r requirements.txt`.
- **Port `8000` is already in use:** Run on another port by setting the `PORT` environment variable before starting `server.py` (for example, `$env:PORT=8080; python server.py` on PowerShell or `PORT=8080 python server.py` on macOS/Linux).
- **AI request returns a model error:** Open **AI Configuration** and verify your selected provider matches your API key and Model ID (or click one of the suggested model buttons under Model ID).

---

## Disclaimer

Astro Custos is an educational and comparative research tool for historical astronomical and symbolic systems. Outputs represent traditional symbolic frameworks rather than empirical science and must not be used for medical, legal, diagnostic, or financial decisions.
