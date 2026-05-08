# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the app

Dependencies are installed in a local virtual environment (`.venv`):

```powershell
# Install dependencies
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Run the app (opens http://localhost:8501)
.\.venv\Scripts\streamlit.exe run app.py
```

There are no tests or linting configured for this project.

## Architecture

Single-file app (`app.py`). Execution flows top-to-bottom on every Streamlit rerun:

1. **Sidebar widgets** — user sets 3 tickers, date range, and MM toggles (module-level variables used downstream by `construir_grafico_preco`)
2. **`carregar_dados(ticker, inicio, fim)`** — fetches OHLCV from Yahoo Finance via `yf.download`, flattens any MultiIndex columns, strips timezone from the DatetimeIndex, then appends `MM20`/`MM50` rolling columns. Cached with `@st.cache_data(ttl=3600)`.
3. **Per-ticker tabs** — metrics (`st.metric`), Plotly price+MA chart, last-10-rows table
4. **Comparative chart** — normalised return `(Close / Close.iloc[0] - 1) * 100` for all 3 tickers on one figure

## GitHub repository

Repo: **https://github.com/hugoramoskpi/dashboard-acoes-2026**

Auto-push is configured via `.claude/settings.json` + `.claude/auto-push.ps1`. After every `Write` or `Edit` tool call, a `PostToolUse` hook runs the script which:
- Stages `app.py`, `requirements.txt`, `README.md`, `CLAUDE.md`, `.gitignore`
- Skips if nothing changed
- Commits with message `auto: YYYY-MM-DD HH:mm` and pushes to `origin master`

To push files not covered by the hook (e.g. new files), run manually:
```powershell
git add <file>; git commit -m "message"; git push
```

## Key gotchas

- **B3 tickers** require the `.SA` suffix in yfinance (e.g. `PETR4.SA`). The sidebar hint reminds users.
- **MultiIndex columns**: `yf.download` for a single ticker still returns a MultiIndex in yfinance ≥ 1.x — the loader flattens it with `df.columns.get_level_values(0)`.
- **MM50 with short windows**: fewer than 50 trading days of data leaves the MM50 series partially `NaN` at the start — this is expected.
- **yfinance version**: must be ≥ 1.0 (pinned to 1.3.0). Earlier versions (0.2.x) fail against the current Yahoo Finance API with a `possibly delisted` error on valid tickers.
