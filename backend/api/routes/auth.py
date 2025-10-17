# api/routes/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from core.database import async_session
from core.security import hash_password, verify_password, create_access_token
from models.user import User
from schemas.user import UserCreate, UserLogin, UserOut

router = APIRouter(prefix="/auth", tags=["Auth"])

# Получаем сессию из SQLAlchemy
async def get_db():
    async with async_session() as session:
        yield session

# Регистрация пользователя
@router.post("/register", response_model=UserOut)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    query = await db.execute(select(User).where(User.email == user_data.email))
    existing_user = query.scalar_one_or_none()
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")

    user = User(email=user_data.email, password=hash_password(user_data.password))
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

# Авторизация пользователя
@router.post("/login")
async def login(user_data: UserLogin, db: AsyncSession = Depends(get_db)):
    query = await db.execute(select(User).where(User.email == user_data.email))
    user = query.scalar_one_or_none()

    if not user or not verify_password(user_data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user.email})
    return {"access_token": token, "token_type": "bearer"}
