"""
navic_bot - Entry point.
Starts the HTTP health server and the Telegram bot concurrently.
"""

import asyncio
import logging
import os

from dotenv import load_dotenv

from bot.bot import create_bot
from server.server import create_app
from tools.logger import setup_logging

load_dotenv()


async def main() -> None:
    setup_logging()
    log = logging.getLogger(__name__)

    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not set in the environment.")

    if os.environ.get("OPENAI_API_KEY"):
        log.info("OPENAI_API_KEY detected — AI features enabled.")
    else:
        log.warning("OPENAI_API_KEY not set — AI features will be disabled.")

    host = os.environ.get("SERVER_HOST", "0.0.0.0")
    port = int(os.environ.get("PORT") or os.environ.get("SERVER_PORT", "8080"))

    log.info("Starting navic_bot …")

    app, runner, site = await create_app(host, port)
    bot_task = asyncio.create_task(create_bot(token))

    log.info("HTTP server listening on %s:%s", host, port)
    log.info("Telegram bot polling started.")

    try:
        await bot_task
    finally:
        await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
