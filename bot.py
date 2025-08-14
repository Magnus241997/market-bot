import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    Application,
)
import requests

from ollama_client import summarize_market
from fred_data import get_macro_snapshot
from macro_expanded import get_macro_expanded_snapshot

# Setup logging
logging.basicConfig(
    filename="bot_output.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

print("🔧 Starting bot.py...")

# Load environment variables
load_dotenv()
TELEGRAM_TOKEN = os.getenv("BOT_TOKEN", "").strip()
OWNER_ID = os.getenv("OWNER_ID", "").strip()
OLLAMA_URL = os.getenv("OLLAMA_URL", "").strip()

# Validate token
if not TELEGRAM_TOKEN or ":" not in TELEGRAM_TOKEN or TELEGRAM_TOKEN.startswith("-"):
    logging.error(f"❌ BOT_TOKEN is invalid: {TELEGRAM_TOKEN}")
    print("❌ BOT_TOKEN is invalid. Check your .env file.")
    raise ValueError("Invalid BOT_TOKEN")

# Command: /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logging.info(f"/start received from {update.effective_user.username}")
    await update.message.reply_text("✅ Bot is alive and ready!")

# Command: /summary
async def summary(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logging.info(f"/summary received from {update.effective_user.username}")
    try:
        raw_data = get_macro_snapshot()
        summary_text = summarize_market(raw_data)
        await update.message.reply_text(summary_text)
    except Exception as e:
        logging.error(f"❌ Error generating summary: {e}")
        await update.message.reply_text("⚠️ Failed to generate summary.")

# Command: /macro
async def macro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logging.info(f"/macro received from {update.effective_user.username}")
    try:
        snapshot = get_macro_snapshot()
        await update.message.reply_text(snapshot, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"❌ Error sending macro snapshot: {e}")
        await update.message.reply_text("⚠️ Failed to fetch macro snapshot.")

# Command: /macrox
async def macrox(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logging.info(f"/macrox received from {update.effective_user.username}")
    try:
        snapshot = get_macro_expanded_snapshot()
        await update.message.reply_text(snapshot, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"❌ Error sending expanded macro snapshot: {e}")
        await update.message.reply_text("⚠️ Failed to fetch expanded macro data.")

# Command: /health
async def health(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        response = requests.get(OLLAMA_URL.replace("/api/generate", ""), timeout=5)
        if response.status_code == 200:
            await update.message.reply_text("✅ Ollama is online.")
        else:
            await update.message.reply_text("⚠️ Ollama responded with an error.")
    except Exception as e:
        await update.message.reply_text(f"❌ Ollama unreachable: {e}")

# Notify owner when bot starts
async def notify_owner(app: Application):
    if OWNER_ID.isdigit():
        await app.bot.send_message(chat_id=int(OWNER_ID), text="🤖 Bot is now online!")
        logging.info("✅ Startup message sent to owner.")
    else:
        logging.warning("⚠️ OWNER_ID not set or invalid.")

# Main bot setup
def main():
    print("🚀 Building bot...")
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("summary", summary))
    app.add_handler(CommandHandler("macro", macro))
    app.add_handler(CommandHandler("macrox", macrox))
    app.add_handler(CommandHandler("health", health))
    app.post_init = notify_owner
    logging.info("✅ Bot is running...")
    print("✅ Bot is running. Waiting for Telegram messages...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logging.error(f"❌ Bot crashed: {e}")
        print(f"❌ Bot crashed: {e}")
        raise