# core/init_db.py
import asyncio
from core.database import engine, Base
from models.user import User

async def init_db():
    async with engine.begin() as conn:
        print("Создаём таблицы...")
        await conn.run_sync(Base.metadata.create_all)
        print("✅ Таблицы успешно созданы!")

if __name__ == "__main__":
    asyncio.run(init_db())
