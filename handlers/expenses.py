# handlers/expenses.py
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import get_user_id, add_expense, get_user_cards
from keyboards import get_categories_kb, get_cards_kb

router = Router()
CATEGORIES = ["такси", "рестораны", "маркетплейс", "перевод", "супермаркет", "подписки", "жкх"]
class AddExpenseState(StatesGroup):
    choosing_category = State()
    entering_amount = State()
    choosing_card = State()


@router.message(F.text == "Добавить трату")
async def add_expense_start(message: types.Message, state: FSMContext):
    user_id = await get_user_id(message.from_user.id)
    if not user_id:
        await message.answer("Сначала запустите бота командой /start")
        return
    

    await message.answer("Выберите категорию траты:", reply_markup=get_categories_kb())
    await state.set_state(AddExpenseState.choosing_category)


@router.callback_query(F.data.startswith("category_"))
async def process_category(callback: types.CallbackQuery, state: FSMContext):
    category = callback.data.replace("category_", "")
    

    await state.update_data(category=category)
    
    await callback.message.edit_text(f"Категория: {category}\n\nВведите сумму траты:")
    await state.set_state(AddExpenseState.entering_amount)
    await callback.answer()


@router.message(AddExpenseState.entering_amount)
async def process_amount(message: types.Message, state: FSMContext):
    try:
        amount = float(message.text)
        if amount <= 0:
            await message.answer("Сумма должна быть больше нуля. Введите еще раз:")
            return

        await state.update_data(amount=amount)
        

        user_id = await get_user_id(message.from_user.id)
        cards = await get_user_cards(user_id)
        
        if not cards:
            await message.answer("У вас нет добавленных карт. Сначала добавьте карту.")
            await state.clear()
            return
        

        await message.answer("Выберите карту для списания:", reply_markup=get_cards_kb(cards))
        await state.set_state(AddExpenseState.choosing_card)
        
    except ValueError:
        await message.answer("Некорректная сумма. Введите число:")

@router.callback_query(F.data.startswith("card_"))
async def process_card(callback: types.CallbackQuery, state: FSMContext):
    try:
        card_id = int(callback.data.replace("card_", ""))
        
        # Достаем данные из состояния
        data = await state.get_data()
        category = data['category']
        amount = data['amount']
        
        # Получаем user_id
        user_id = await get_user_id(callback.from_user.id)
        
        # Получаем информацию о карте по ID
        from database import get_card_by_id  # Добавляем импорт
        card_data = await get_card_by_id(user_id, card_id)
        
        if not card_data:
            await callback.message.answer("❌ Ошибка: карта не найдена")
            await state.clear()
            return
        
        # Добавляем трату в БД
        await add_expense(user_id, amount, category, card_id)
        
        # Рассчитываем новый баланс
        new_balance = card_data["balance"] - amount
        
        await callback.message.edit_text(
            f"✅ Трата добавлена!\n"
            f"• Категория: {category}\n"
            f"• Сумма: {amount}р\n"
            f"• Списано с карты: {card_data['name']}\n"
            f"• Новый баланс: {new_balance}р"
        )
        
        await state.clear()
        await callback.answer()
        
    except Exception as e:
        await callback.message.answer("❌ Произошла ошибка при обработке траты")
        print(f"Error: {e}")
        await state.clear()