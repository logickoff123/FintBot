# handlers/statistics.py
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from database import get_user_id, get_expenses_stats, get_total_expenses
from keyboards import get_statistics_period_kb

router = Router()

# Вспомогательная функция для названий периодов (ПЕРЕМЕСТИЛИ В НАЧАЛО!)
def get_period_name(period: str) -> str:
    if period == 'day':
        return "день"
    elif period == 'week':
        return "неделю"
    else:
        return "месяц"

# Обработчик кнопки "Статистика"
@router.message(F.text == "Статистика")
async def show_statistics_menu(message: types.Message):
    user_id = await get_user_id(message.from_user.id)
    if not user_id:
        await message.answer("Сначала запустите бота командой /start")
        return
    
    await message.answer(
        "📊 Выберите период для статистики:",
        reply_markup=get_statistics_period_kb()
    )

# Обработчик выбора периода
@router.callback_query(F.data.startswith("stat_"))
async def show_statistics(callback: types.CallbackQuery):
    try:
        period = callback.data.replace("stat_", "")
        user_id = await get_user_id(callback.from_user.id)
        
        # Получаем статистику
        stats = await get_expenses_stats(user_id, period)
        total = await get_total_expenses(user_id, period)
        
        # Формируем сообщение
        if not stats:
            await callback.message.edit_text(
                f"📊 Статистика за {get_period_name(period)}:\n"
                f"Нет данных о тратах 😊"
            )
            await callback.answer()
            return
        
        period_name = get_period_name(period)
        message_text = f"📊 Статистика за {period_name}:\n\n"
        message_text += f"💸 Общая сумма: {total}р\n\n"
        
        for item in stats:
            message_text += f"• {item['category']}: {item['total']}р ({item['count']} покупок)\n"
        
        await callback.message.edit_text(message_text)
        await callback.answer()
        
    except Exception as e:
        await callback.message.answer("❌ Ошибка при получении статистики")
        print(f"Error: {e}")