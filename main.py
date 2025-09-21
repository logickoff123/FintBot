# main.py
import asyncio
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from handlers.start import router as start_router
# main.py
import asyncio
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from handlers.start import router as start_router
from handlers.cards import router as cards_router
from handlers.expenses import router as expenses_router
from handlers.statistics import router as statistics_router
from handlers.goals import router as goals_router  # Добавляем импорт

async def main():
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    
    dp.include_router(start_router)
    dp.include_router(cards_router)
    dp.include_router(expenses_router)
    dp.include_router(statistics_router)
    dp.include_router(goals_router)  
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())