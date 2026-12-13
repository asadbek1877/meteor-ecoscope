# TerraShift OS

Команда Meteor, NASA Space Apps Challenge 2026, challenge "Field Shift: Adapting Farms with NASA Data".

## Структура

- `backend/` — серверная часть
- `frontend/` — веб-интерфейс
- `telegram_bot/` — Telegram-бот
- `tests/` — тесты

## Как запустить бота

1. Установить зависимости:
   ```
   pip install -r telegram_bot/requirements.txt
   ```
2. Задать переменные окружения `BOT_TOKEN` и `API_URL` (шаблон — в `.env.example`).
3. Запустить:
   ```
   python telegram_bot/bot.py
   ```
