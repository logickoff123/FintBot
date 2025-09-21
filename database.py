import aiosqlite

DB_PATH = "database.db"

async def create_tables():  
    async with aiosqlite.connect(DB_PATH) as db:
        # Таблица пользователей 
        await db.execute('''
                CREATE TABLE IF NOT EXISTS users(
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        tg_id INTEGER  UNIQUE NOT NULL
                )
                          ''')
        # Таблица карт 
        await db.execute('''
                CREATE TABLE IF NOT EXISTS cards(
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER  NOT NULL,
                        name TEXT NOT NULL,
                        balance REAL DEFAULT 0,
                        FOREIGN KEY (user_id) REFERENCES users (id) 
                )
                          ''')
        # Таблица трат
        await db.execute('''
                CREATE TABLE IF NOT EXISTS expenses(
                        id INTEGER PRIMARY KEY AUTOINCREMENT, 
                        user_id INTEGER  NOT NULL, 
                        amount REAL NOT NULL, 
                        category TEXT NOT NULL, 
                        card_id INTEGER  NOT NULL, 
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP, 
                        FOREIGN KEY (user_id) REFERENCES users (id),
                        FOREIGN KEY (card_id) REFERENCES cards (id) 
                )
                          ''')

        # Таблица целей 
        await db.execute('''
                CREATE TABLE IF NOT EXISTS goals(
                        id INTEGER PRIMARY KEY AUTOINCREMENT,  
                        user_id INTEGER  NOT NULL, 
                        name TEXT NOT NULL, 
                        target_amount REAL DEFAULT 0, 
                        current_amount REAL DEFAULT 0,
                        FOREIGN KEY (user_id) REFERENCES users (id)
                )
                          ''')
        await db.commit()

async def test_database():
    await create_tables()  
    print("Ебало на ноль, все успешно, мы ракеты")  

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_database())

# добавляет юзера

async def add_user(tg_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR IGNORE INTO users (tg_id) VALUES (?)", (tg_id,))
        await db.commit()

async def get_user_id (tg_id: int)-> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT id FROM users WHERE tg_id = ?", (tg_id,))
        user = await cursor.fetchone()
        return user[0] if user else None

async def add_card(user_id: int, card_name: str, balance: float):
    """Добавляет новую карту пользователю"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO cards (user_id, name, balance) VALUES (?, ?, ?)",
            (user_id, card_name, balance)
        )
        await db.commit()

async def get_user_cards(user_id: int):
    """Возвращает все карты пользователя"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT id, name, balance FROM cards WHERE user_id = ? ORDER BY id",
            (user_id,)
        )
        cards = await cursor.fetchall()
        return [{"id": card[0], "name": card[1], "balance": card[2]} for card in cards]

# database.py (дополнительные функции для трат)

async def add_expense(user_id: int, amount: float, category: str, card_id: int):
    """Добавляет запись о трате и списывает деньги с карты"""
    async with aiosqlite.connect(DB_PATH) as db:
        # Начинаем транзакцию (важно делать оба действия вместе)
        async with db.execute("BEGIN TRANSACTION"):
            # 1. Добавляем запись в expenses
            await db.execute(
                "INSERT INTO expenses (user_id, amount, category, card_id) VALUES (?, ?, ?, ?)",
                (user_id, amount, category, card_id)
            )
            # 2. Списываем деньги с карты
            await db.execute(
                "UPDATE cards SET balance = balance - ? WHERE id = ? AND user_id = ?",
                (amount, card_id, user_id)
            )
        await db.commit()

async def get_card_by_name(user_id: int, card_name: str):
    """Находит карту пользователя по названию"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT id, name, balance FROM cards WHERE user_id = ? AND LOWER(name) = LOWER(?)",
            (user_id, card_name.strip())
        )
        card = await cursor.fetchone()
        return {"id": card[0], "name": card[1], "balance": card[2]} if card else None

async def get_card_by_id(user_id: int, card_id: int):
    """Находит карту пользователя по ID"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT id, name, balance FROM cards WHERE user_id = ? AND id = ?",
            (user_id, card_id)
        )
        card = await cursor.fetchone()
        return {"id": card[0], "name": card[1], "balance": card[2]} if card else None
    
# database.py (функции для статистики)

async def get_expenses_stats(user_id: int, period: str = 'month'):
    """Возвращает статистику трат за период"""
    async with aiosqlite.connect(DB_PATH) as db:
        # Определяем условие для периода
        if period == 'day':
            date_condition = "date(created_at) = date('now')"
            order_by = "ORDER BY created_at DESC"
        elif period == 'week':
            date_condition = "date(created_at) >= date('now', '-7 days')"
            order_by = "ORDER BY total DESC"
        else:  # month -> последние 30 дней
            date_condition = "date(created_at) >= date('now', '-30 days')"
            order_by = "ORDER BY total DESC"
        
        cursor = await db.execute(f"""
            SELECT category, SUM(amount) as total, COUNT(*) as count
            FROM expenses 
            WHERE user_id = ? AND {date_condition}
            GROUP BY category
            {order_by}
        """, (user_id,))
        
        stats = await cursor.fetchall()
        return [{"category": row[0], "total": row[1], "count": row[2]} for row in stats]

async def get_total_expenses(user_id: int, period: str = 'month'):
    """Возвращает общую сумму трат за период"""
    async with aiosqlite.connect(DB_PATH) as db:
        if period == 'day':
            date_condition = "date(created_at) = date('now')"
        elif period == 'week':
            date_condition = "date(created_at) >= date('now', '-7 days')"
        else:  # month -> последние 30 дней
            date_condition = "date(created_at) >= date('now', '-30 days')"
        
        cursor = await db.execute(f"""
            SELECT SUM(amount) as total
            FROM expenses 
            WHERE user_id = ? AND {date_condition}
        """, (user_id,))
        
        total = await cursor.fetchone()
        return total[0] or 0
# database.py (функции для работы с целями)

async def add_goal(user_id: int, goal_name: str, target_amount: float):
    """Добавляет новую цель"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO goals (user_id, name, target_amount, current_amount) VALUES (?, ?, ?, 0)",
            (user_id, goal_name, target_amount)
        )
        await db.commit()

async def get_user_goals(user_id: int):
    """Возвращает все цели пользователя"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """SELECT id, name, target_amount, current_amount 
               FROM goals WHERE user_id = ? 
               ORDER BY current_amount DESC""",
            (user_id,)
        )
        goals = await cursor.fetchall()
        return [{"id": row[0], "name": row[1], "target": row[2], "current": row[3]} for row in goals]

async def update_goal_progress(goal_id: int, user_id: int, amount: float):
    """Пополняет цель на указанную сумму"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE goals SET current_amount = current_amount + ? WHERE id = ? AND user_id = ?",
            (amount, goal_id, user_id)
        )
        await db.commit()

async def get_goal_by_id(user_id: int, goal_id: int):
    """Находит цель по ID"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT id, name, target_amount, current_amount FROM goals WHERE id = ? AND user_id = ?",
            (goal_id, user_id)
        )
        goal = await cursor.fetchone()
        return {"id": goal[0], "name": goal[1], "target": goal[2], "current": goal[3]} if goal else None