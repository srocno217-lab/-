# Telegram Feedback Bot

Простой бот для сбора обратной связи: пересылает все сообщения из личного чата администратору и отвечает пользователю, что сообщение доставлено.

## Настройка
1. Создайте токен у [@BotFather](https://t.me/BotFather) и запишите значение в `TELEGRAM_TOKEN`.
2. Узнайте chat id администратора (можно через @RawDataBot или `curl https://api.telegram.org/bot<token>/getUpdates`).
3. Скопируйте пример `.env` и укажите chat id администратора (токен уже прописан):

```bash
cp .env.example .env
sed -i 's/<admin_chat_id>/123456789/' .env  # подставьте нужный id
```

Или экспортируйте переменные среды вручную:

```bash
export TELEGRAM_TOKEN="8286149258:AAGZfq130VUUHbTtmBuI6Ha3WAw5BS0YQow"
export ADMIN_CHAT_ID="<admin_chat_id>"
```

4. Установите зависимости и запустите бота:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python feedback_bot.py
```

## Как работает
- `/start` и `/help` отправляют краткую подсказку.
- Любое другое личное сообщение пересылается администратору.
- Текстовые сообщения передаются как новый текст; медиа и голосовые сообщения пересылаются целиком.
- Пользователь получает подтверждение о доставке.

## Полезное
- При необходимости задайте webhook или добавьте дополнительную валидацию сообщений в `feedback_bot.py`.
- Логи выводятся в stdout для удобства мониторинга.
