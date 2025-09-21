from aiogram import Router, types
from aiogram.filters import Command
from keyboards import main_kb
from database import add_user

router = Router()

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    # При старте проверяем, что таблицы созданы
    await add_user(message.from_user.id)
    
    
    await message.answer(
        "Привет! Я твой финансовый помощник. Выбери действие:",
        reply_markup=main_kb
    )