import logging
import os
from dataclasses import dataclass

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


@dataclass(frozen=True)
class BotConfig:
    token: str
    admin_chat_id: int

    @staticmethod
    def from_env() -> "BotConfig":
        token = os.getenv("TELEGRAM_TOKEN")
        admin_chat_id = os.getenv("ADMIN_CHAT_ID")

        if not token:
            raise RuntimeError("Environment variable TELEGRAM_TOKEN is required")

        if not admin_chat_id:
            raise RuntimeError("Environment variable ADMIN_CHAT_ID is required")

        return BotConfig(token=token, admin_chat_id=int(admin_chat_id))


def format_user(update: Update) -> str:
    user = update.effective_user
    if not user:
        return "<unknown user>"

    name_parts = [user.first_name or "", user.last_name or ""]
    full_name = " ".join(part for part in name_parts if part).strip()
    username = f"@{user.username}" if user.username else "(без username)"
    return f"{full_name} {username} (id: {user.id})".strip()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_display = format_user(update)
    message = (
        "Привет! Отправьте любое сообщение, и я перешлю его администратору.\n"
        "Можно отправлять текст, фото или голосовые комментарии."
    )
    await update.message.reply_text(message)
    logging.info("Started dialog with %s", user_display)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Я собираю обратную связь. Отправьте сообщение — я перешлю его администратору."
    )


async def forward_feedback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, config: BotConfig
) -> None:
    if not update.message:
        return

    user_display = format_user(update)
    header = f"Новое сообщение от {user_display}:"

    await context.bot.send_message(chat_id=config.admin_chat_id, text=header)

    if update.message.text:
        await context.bot.send_message(
            chat_id=config.admin_chat_id, text=update.message.text_html_urled,
            parse_mode=None,
        )
    else:
        await context.bot.forward_message(
            chat_id=config.admin_chat_id,
            from_chat_id=update.message.chat_id,
            message_id=update.message.message_id,
        )

    await update.message.reply_text(
        "Спасибо! Ваше сообщение отправлено. Если нужно, администратор свяжется с вами."
    )
    logging.info("Forwarded message from %s", user_display)


async def main() -> None:
    config = BotConfig.from_env()
    app = Application.builder().token(config.token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))

    feedback_handler = MessageHandler(
        filters.ChatType.PRIVATE & ~filters.COMMAND,
        lambda update, context: forward_feedback(update, context, config),
    )
    app.add_handler(feedback_handler)

    logging.info("Bot is starting")
    await app.run_polling()


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
