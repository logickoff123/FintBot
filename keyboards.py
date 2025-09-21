from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

# Главное меню
main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Добавить карту"), KeyboardButton(text="Мои карты")],
        [KeyboardButton(text="Добавить трату"), KeyboardButton(text="Статистика")],
        [KeyboardButton(text="Добавить цель"), KeyboardButton(text="Мои цели")]
    ],
    resize_keyboard=True
)

# Клавиатура с категориями
def get_categories_kb():
    categories = ["такси", "рестораны", "маркетплейс", "перевод", "супермаркет", "подписки", "жкх"]
    builder = InlineKeyboardBuilder()
    for category in categories:
        builder.button(text=category, callback_data=f"category_{category}")
    builder.adjust(2)
    return builder.as_markup()

# Клавиатура с картами пользователя
def get_cards_kb(cards):
    builder = InlineKeyboardBuilder()
    for card in cards:
        builder.button(text=f"{card['name']} ({card['balance']}р)", callback_data=f"card_{card['id']}")
    builder.adjust(1)
    return builder.as_markup()

# Клавиатура для выбора периода статистики
def get_statistics_period_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="📅 За день", callback_data="stat_day")
    builder.button(text="📆 За неделю", callback_data="stat_week") 
    builder.button(text="📈 За месяц", callback_data="stat_month")
    builder.adjust(1)
    return builder.as_markup()