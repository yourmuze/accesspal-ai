# syntax=docker/dockerfile:1

FROM python:3.11-slim

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y build-essential libpq-dev

# Рабочая директория
WORKDIR /app

# Копируем requirements и устанавливаем зависимости
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Копируем всё остальное
COPY . .

# Команда по умолчанию (может быть переопределена)
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
