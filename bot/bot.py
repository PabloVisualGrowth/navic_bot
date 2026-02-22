"""
Telegram bot module.
Defines all command handlers and starts polling.
"""

import logging

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

log = logging.getLogger(__name__)


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /start command."""
    user = update.effective_user
    await update.message.reply_text(
        f"Hola, {user.first_name}! Soy navic_bot. Escribe /health para verificar mi estado."
    )
    log.info("/start called by user_id=%s", user.id)


async def cmd_health(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /health command."""
    await update.message.reply_text("OK")
    log.info("/health called by user_id=%s", update.effective_user.id)


async def create_bot(token: str) -> None:
    """Build the Application, register handlers, and run polling until stopped."""
    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("health", cmd_health))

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
