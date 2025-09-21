from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import get_user_id, add_card, get_user_cards

router = Router()

# Создаем состояния для FSM
class AddCardState(StatesGroup):
    waiting_for_card_data = State()  # Состояние ожидания данных карты

# Обработчик кнопки "Добавить карту"
@router.message(F.text == "Добавить карту")
async def add_card_start(message: types.Message, state: FSMContext):
    # Получаем user_id чтобы убедиться что пользователь есть в БД
    user_id = await get_user_id(message.from_user.id)
    
    if not user_id:
        await message.answer("Сначала запустите бота командой /start")
        return
    
    # Устанавливаем состояние ожидания данных карты
    await state.set_state(AddCardState.waiting_for_card_data)
    await message.answer(
        "Введите название карты и начальный баланс через пробел:\n"
        "Пример: <code>Сбер 10000</code>", 
        parse_mode="HTML"
    )

# Обработчик для состояния ожидания данных карты
@router.message(AddCardState.waiting_for_card_data)
async def process_card_data(message: types.Message, state: FSMContext):
    try:
        # Разбиваем сообщение на части
        data = message.text.split()
        
        # Проверяем что введено至少 два слова
        if len(data) < 2:
            await message.answer(
                "Ошибка! Нужно ввести название и сумму через пробел\n"
                "Пример: <code>Тинькофф 5000</code>", 
                parse_mode="HTML"
            )
            return
        
        # Название карты - все слова кроме последнего
        card_name = " ".join(data[:-1])
        # Сумма - последнее слово
        amount = float(data[-1])
        
        # Получаем user_id
        user_id = await get_user_id(message.from_user.id)
        
        # Добавляем карту в базу
        await add_card(user_id, card_name, amount)
        
        await message.answer(f"✅ Карта '{card_name}' с балансом {amount}р успешно добавлена!")
        
    except ValueError:
        await message.answer("❌ Ошибка! Сумма должна быть числом. Попробуйте еще раз.")
    except Exception as e:
        await message.answer("❌ Произошла ошибка. Попробуйте еще раз.")
        print(f"Error: {e}")
    finally:
        # Выходим из состояния FSM
        await state.clear()

# Обработчик кнопки "Мои карты" (оставляем как было)
@router.message(F.text == "Мои карты")
async def show_cards(message: types.Message):
    user_id = await get_user_id(message.from_user.id)

    if not user_id:
        await message.answer("Сначала запустите бота командой /start")
        return
    
    cards = await get_user_cards(user_id)

    if not cards:
        await message.answer("У вас пока нет добавленных карт.") 
        return
    
    cards_text = "💳 Ваши карты:\n\n"
    for card in cards:
        cards_text += f"• {card['name']}: {card['balance']}р\n"
    
    await message.answer(cards_text)