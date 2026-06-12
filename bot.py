"""
USD -> IQD Telegram bot.

Mirrors the website logic:
  - Official rate: fetched live from a free API (CBI peg, ~1,310-1,320).
  - Market/street rate: manual, because no free API carries it.

Commands:
  /start            - welcome + usage
  /rate             - show the current official and market rates
  /setmarket <num>  - set the market (street) rate, e.g. /setmarket 1480
  <number>          - convert that USD amount to IQD with both rates

Run:
  pip install -r requirements.txt
  set BOT_TOKEN=123:abc   (Windows PowerShell: $env:BOT_TOKEN="123:abc")
  python bot.py
"""

import os
import requests
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

API_URL = "https://open.er-api.com/v6/latest/USD"
FALLBACK_OFFICIAL = 1320.0   # used only if the live fetch fails
DEFAULT_MARKET = 1480.0      # editable per-chat with /setmarket

# Per-chat market rate overrides (in memory). Resets when the bot restarts.
market_rates: dict[int, float] = {}


def get_official_rate() -> tuple[float, bool]:
    """Return (rate, is_live). Falls back to a constant if the API fails."""
    try:
        data = requests.get(API_URL, timeout=10).json()
        rate = data["rates"]["IQD"]
        return float(rate), True
    except Exception:
        return FALLBACK_OFFICIAL, False


def fmt(n: float) -> str:
    return f"{n:,.0f}"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "💵 *USD → IQD Converter*\n\n"
        "Send me a USD amount and I'll convert it to Iraqi Dinar using:\n"
        "• *Official* rate (live, CBI peg)\n"
        "• *Market* rate (you set it)\n\n"
        "Examples:\n"
        "`100`  → convert $100\n"
        "`/rate`  → show current rates\n"
        "`/setmarket 1480`  → set the street rate",
        parse_mode="Markdown",
    )


async def rate(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    official, is_live = get_official_rate()
    market = market_rates.get(update.effective_chat.id, DEFAULT_MARKET)
    tag = "live" if is_live else "fallback"
    await update.message.reply_text(
        f"📊 *Current rates (IQD per USD)*\n\n"
        f"• Official: *{fmt(official)}* ({tag})\n"
        f"• Market: *{fmt(market)}* (manual)\n\n"
        f"Change the market rate with `/setmarket <number>`",
        parse_mode="Markdown",
    )


async def setmarket(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("Usage: `/setmarket 1480`", parse_mode="Markdown")
        return
    try:
        value = float(context.args[0].replace(",", ""))
        if value <= 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text("Please send a positive number, e.g. `/setmarket 1480`",
                                        parse_mode="Markdown")
        return
    market_rates[update.effective_chat.id] = value
    await update.message.reply_text(f"✅ Market rate set to *{fmt(value)}* IQD/USD.",
                                    parse_mode="Markdown")


async def convert(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text.strip().replace(",", "").replace("$", "")
    try:
        amount = float(text)
        if amount < 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text(
            "Send a number (USD) to convert, or /start for help.")
        return

    official, is_live = get_official_rate()
    market = market_rates.get(update.effective_chat.id, DEFAULT_MARKET)
    tag = "live" if is_live else "fallback"

    await update.message.reply_text(
        f"💵 *${fmt(amount)} USD =*\n\n"
        f"🏛 Official: *{fmt(amount * official)}* IQD\n"
        f"     _(rate {fmt(official)}, {tag})_\n\n"
        f"🏪 Market: *{fmt(amount * market)}* IQD\n"
        f"     _(rate {fmt(market)}, manual)_",
        parse_mode="Markdown",
    )


def main() -> None:
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise SystemExit("Set the BOT_TOKEN environment variable first.")

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", start))
    app.add_handler(CommandHandler("rate", rate))
    app.add_handler(CommandHandler("setmarket", setmarket))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, convert))

    print("Bot is running. Press Ctrl+C to stop.")
    app.run_polling()


if __name__ == "__main__":
    main()
