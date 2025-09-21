# handlers/goals.py
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import get_user_id, add_goal, get_user_goals

router = Router()

# Состояния для добавления цели
class AddGoalState(StatesGroup):
    waiting_for_goal_data = State()

# Обработчик кнопки "Добавить цель"
@router.message(F.text == "Добавить цель")
async def add_goal_start(message: types.Message, state: FSMContext):
    user_id = await get_user_id(message.from_user.id)
    if not user_id:
        await message.answer("Сначала запустите бота командой /start")
        return
    
    await message.answer(
        "Введите название цели и целевую сумму через пробел:\n"
        "Пример: <code>Велосипед 10000</code>", 
        parse_mode="HTML"
    )
    await state.set_state(AddGoalState.waiting_for_goal_data)

# Обработчик ввода данных цели
@router.message(AddGoalState.waiting_for_goal_data)
async def process_goal_data(message: types.Message, state: FSMContext):
    try:
        data = message.text.split()
        
        if len(data) < 2:
            await message.answer(
                "Ошибка! Нужно ввести название и сумму через пробел\n"
                "Пример: <code>Путешествие 50000</code>", 
                parse_mode="HTML"
            )
            return
        
        goal_name = " ".join(data[:-1])
        target_amount = float(data[-1])
        
        if target_amount <= 0:
            await message.answer("Целевая сумма должна быть больше нуля!")
            return
        
        user_id = await get_user_id(message.from_user.id)
        await add_goal(user_id, goal_name, target_amount)
        
        await message.answer(
            f"🎯 Цель добавлена!\n"
            f"• Цель: {goal_name}\n"
            f"• Нужно накопить: {target_amount}р\n"
            f"• Текущий прогресс: 0р (0.0%)"
        )
        
    except ValueError:
        await message.answer("Ошибка! Сумма должна быть числом. Попробуйте еще раз.")
    except Exception as e:
        await message.answer("❌ Произошла ошибка при добавлении цели")
        print(f"Error: {e}")
    finally:
        await state.clear()

# Обработчик кнопки "Мои цели"
@router.message(F.text == "Мои цели")
async def show_goals(message: types.Message):
    user_id = await get_user_id(message.from_user.id)
    if not user_id:
        await message.answer("Сначала запустите бота командой /start")
        return
    
    goals = await get_user_goals(user_id)
    
    if not goals:
        await message.answer("У вас пока нет целей. Добавьте первую цель!")
        return
    
    goals_text = "🎯 Ваши цели:\n\n"
    
    for goal in goals:
        progress_percent = (goal['current'] / goal['target']) * 100 if goal['target'] > 0 else 0
        
        goals_text += (
            f"• {goal['name']}\n"
            f"  {goal['current']}р / {goal['target']}р\n\n"
        )
    
    await message.answer(goals_text)
