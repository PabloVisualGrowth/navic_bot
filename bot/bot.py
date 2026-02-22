"""
Telegram bot module.
Defines all command handlers and starts polling.
"""

import logging

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from bot import openai_client

log = logging.getLogger(__name__)


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /start command."""
    user = update.effective_user
    await update.message.reply_text(
        f"Hola, {user.first_name}! Soy navic_bot.\n"
        "Comandos disponibles:\n"
        "  /ask <pregunta> — pregúntame cualquier cosa\n"
        "  /health        — verifica mi estado\n\n"
        "También puedes escribirme directamente y te responderé."
    )
    log.info("/start called by user_id=%s", user.id)


async def cmd_health(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /health command."""
    await update.message.reply_text("OK")
    log.info("/health called by user_id=%s", update.effective_user.id)


async def cmd_ask(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /ask <question> command."""
    user = update.effective_user
    question = " ".join(context.args).strip() if context.args else ""

    if not question:
        await update.message.reply_text("Uso: /ask <tu pregunta>")
        return

    log.info("/ask called by user_id=%s — question length=%d", user.id, len(question))
    await update.message.chat.send_action("typing")

    reply = await openai_client.ask(question)
    await update.message.reply_text(reply)


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for plain text messages — responds via OpenAI."""
    user = update.effective_user
    text = update.message.text or ""

    log.info("Text message from user_id=%s — length=%d", user.id, len(text))
    await update.message.chat.send_action("typing")

    reply = await openai_client.ask(text)
    await update.message.reply_text(reply)


async def create_bot(token: str) -> None:
    """Build the Application, register handlers, and run polling until stopped."""
    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("health", cmd_health))
    app.add_handler(CommandHandler("ask", cmd_ask))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    log.info("Telegram Application built; starting polling …")
    await app.initialize()
    await app.start()
    await app.updater.start_polling(drop_pending_updates=True)

    # Keep running until the event loop is cancelled
    import asyncio
    stop_event = asyncio.Event()
    try:
        await stop_event.wait()
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()
