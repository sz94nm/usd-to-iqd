# USD → IQD Converter

A simple, single-page website to convert **US Dollars (USD)** to **Iraqi Dinar (IQD)** using two rates:

1. **Official exchange rate** — fetched **live** from a free API
   ([open.er-api.com](https://open.er-api.com)), which carries the Central Bank
   of Iraq peg (~1,310–1,320 IQD/USD). You can still override it manually.
2. **Market (parallel/street) exchange rate** — **entered manually**.

### Why the market rate isn't automatic
Free exchange-rate APIs only publish the **official** IQD peg. The real
parallel/street rate (currently ~1,400–1,500) is set by money exchangers in
local markets and is **not available in any free machine-readable feed**. To
avoid showing a misleadingly-labeled "live" number, the market rate is a manual
input you update from a trusted local source.

## Run locally

Just open `index.html` in any browser. No build step, no dependencies.

## Deploy to GitHub Pages

1. Create a new GitHub repository and push these files:
   ```bash
   git init
   git add .
   git commit -m "USD to IQD converter"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<repo-name>.git
   git push -u origin main
   ```
2. On GitHub, go to **Settings → Pages**.
3. Under **Source**, choose **Deploy from a branch**, select `main` / `root`, and save.
4. Your site will be live at `https://<your-username>.github.io/<repo-name>/`.

## Telegram bot

The same converter is also a Telegram bot (`bot.py`). It can't run on GitHub
Pages (that's static only) — it needs a process running somewhere (your PC, or a
host like Railway / Render / a VPS).

### 1. Create the bot
1. In Telegram, message **@BotFather** → `/newbot` → follow the prompts.
2. Copy the **token** it gives you (looks like `123456:ABC-DEF...`).

### 2. Install & run
```powershell
# Install Python 3.10+ from https://python.org first, then:
pip install -r requirements.txt

# Set your token (Windows PowerShell):
$env:BOT_TOKEN = "123456:ABC-DEF..."

python bot.py
```

### 3. Use it
- Send a number like `100` → get the official + market conversion.
- `/rate` → show current rates.
- `/setmarket 1480` → set the street/market rate (per chat).

Same accuracy rules as the website: the **official** rate is fetched live; the
**market** rate is whatever you set with `/setmarket` (default 1480).

## Files

- `index.html` — the website (HTML + CSS + JS in one file).
- `bot.py` — the Telegram bot.
- `requirements.txt` — Python dependencies for the bot.
