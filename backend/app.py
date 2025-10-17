# app.py
from fastapi import FastAPI

# Инициализация FastAPI-приложения
app = FastAPI(title="AccessPal AI")

# Простейший эндпоинт для проверки здоровья сервиса
@app.get("/health")
async def health_check():
    """
    Проверяем, что сервер работает.
    """
    return {"status": "ok", "message": "AccessPal AI backend is running!"}

# Точка входа (для локального запуска)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
