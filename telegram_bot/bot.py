import asyncio
import os

import httpx
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandObject, CommandStart
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup

BOT_TOKEN = os.environ["BOT_TOKEN"]
API_URL = os.getenv("API_URL", "")

dp = Dispatcher()

MOCK = {
    "temperature_avg_c": 22.4,
    "precip_sum_mm": 12.5,
    "root_soil_moisture": 0.31,
    "crops": [
        {"name": "Пахта", "risk_best": 60, "risk_expected": 76, "risk_worst": 91},
        {"name": "Сорго", "risk_best": 5, "risk_expected": 14, "risk_worst": 29},
    ],
    "copilot_advice": "Тестовые данные. Реальная рекомендация появится, когда backend будет готов.",
    "cached": True,
}


def parse_coords(text: str) -> tuple[float, float]:
    lat_s, lon_s = text.split("_")
    lat = float(lat_s.replace("p", ".").replace("m", "-"))
    lon = float(lon_s.replace("p", ".").replace("m", "-"))
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("координата вне диапазона")
    return lat, lon


async def analyze(lat: float, lon: float) -> dict:
    if API_URL:
        try:
            async with httpx.AsyncClient(timeout=4) as client:
                r = await client.get(f"{API_URL}/api/analyze", params={"lat": lat, "lon": lon})
                r.raise_for_status()
                return r.json()
        except Exception:
            pass
    return MOCK


def format_report(d: dict, lat: float, lon: float) -> str:
    crops = "\n".join(
        f"• {c['name']}: риск {c['risk_expected']}% ({c['risk_best']}–{c['risk_worst']}%)"
        for c in d["crops"]
    )
    cache_note = "\n⚠️ Кэшированные данные" if d.get("cached") else ""
    return (
        f"📍 {lat:.4f}, {lon:.4f}\n\n"
        f"🌡 Температура: {d['temperature_avg_c']} °C\n"
        f"🌧 Осадки (30 дней): {d['precip_sum_mm']} мм\n"
        f"🌱 Влажность корней: {d['root_soil_moisture']}\n\n"
        f"📊 Культуры:\n{crops}\n\n"
        f"💡 {d['copilot_advice']}{cache_note}"
    )


@dp.message(CommandStart(deep_link=True))
async def start_with_link(message: Message, command: CommandObject):
    try:
        lat, lon = parse_coords(command.args)
    except (ValueError, AttributeError):
        await message.answer("Ссылка неверная. Отправьте геолокацию 👇")
        return await ask_location(message)
    wait = await message.answer("⏳ Получаю данные...")
    data = await analyze(lat, lon)
    await wait.edit_text(format_report(data, lat, lon))


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer("Здравствуйте! Отправьте геолокацию вашего поля 👇")
    await ask_location(message)


async def ask_location(message: Message):
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📍 Отправить геолокацию", request_location=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await message.answer("Нажмите кнопку:", reply_markup=kb)


@dp.message(F.location)
async def got_location(message: Message):
    lat, lon = message.location.latitude, message.location.longitude
    wait = await message.answer("⏳ Получаю данные...")
    data = await analyze(lat, lon)
    await wait.edit_text(format_report(data, lat, lon))


async def main():
    bot = Bot(BOT_TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
