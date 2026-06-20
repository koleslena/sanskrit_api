# Используем легковесный и официальный образ Python
FROM python:3.11-slim

# Устанавливаем системные зависимости (если понадобятся для сборки некоторых библиотек)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# Сначала копируем только файл зависимостей, чтобы эффективно использовать кэш Docker
COPY requirements.txt .

# Устанавливаем зависимости Python
RUN pip install --no-cache-dir -r requirements.txt

# Копируем остальные файлы проекта (код, базы данных, фронтенд)
COPY . .

# Открываем порт, на котором будет работать FastAPI
EXPOSE 8000

# Команда для запуска сервера внутри контейнера
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]