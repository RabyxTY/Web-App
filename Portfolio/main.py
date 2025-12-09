import os
import logging
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, WebAppInfo
from aiohttp import web

# --- КОНФИГУРАЦИЯ ---
# Токен берем из переменных окружения или вписываем сюда (для тестов)
BOT_TOKEN = os.getenv("BOT_TOKEN", "ВСТАВЬ_СЮДА_ТОКЕН_ЕСЛИ_ТЕСТИРУЕШЬ_ЛОКАЛЬНО")

# URL приложения. На Render это будет https://твое-название.onrender.com
# При локальном запуске можно использовать ngrok, иначе WebApp не откроется (нужен HTTPS)
WEBAPP_HOST = "0.0.0.0"
WEBAPP_PORT = int(os.getenv("PORT", 8000))
BASE_URL = os.getenv("RENDER_EXTERNAL_URL", "https://google.com") # Заглушка, заменим при деплое

# --- НАСТРОЙКА БОТА ---
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    # Создаем кнопку, которая открывает WebApp по адресу нашего сервера
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📂 Открыть портфолио", web_app=WebAppInfo(url=f"{BASE_URL}"))]
        ],
        resize_keyboard=True
    )
    await message.answer(
        "Привет! Нажми на кнопку ниже, чтобы открыть мое портфолио 👇",
        reply_markup=kb
    )

# --- НАСТРОЙКА ВЕБ-СЕРВЕРА (AIOHTTP) ---
async def index_handler(request):
    """Отдает index.html при заходе на главную страницу"""
    try:
        with open("templates/index.html", "r", encoding="utf-8") as f:
            content = f.read()
        return web.Response(text=content, content_type="text/html")
    except FileNotFoundError:
        return web.Response(text="Ошибка: файл index.html не найден", status=404)

async def on_startup(app):
    """Запускаем поллинг бота в фоне при старте сервера"""
    asyncio.create_task(dp.start_polling(bot))

# --- ЗАПУСК ---
def main():
    logging.basicConfig(level=logging.INFO)
    
    app = web.Application()
    app.router.add_get('/', index_handler)
    # Если понадобятся CSS/JS файлы отдельно, раскомментируй строку ниже:
    # app.router.add_static('/static/', path='static', name='static')
    
    app.on_startup.append(on_startup)
    
    # Запуск сервера
    web.run_app(app, host=WEBAPP_HOST, port=WEBAPP_PORT)

if __name__ == "__main__":
    main()