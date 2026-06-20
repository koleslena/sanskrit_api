# Sanskrit Dictionaries API (FastAPI)

Асинхронный API-сервер на Python и FastAPI для работы со словарями санскрита (включая Amara, MW и другие). 

## 📁 Структура проекта перед запуском

Структура файлов в репозитории:

```text
├── main.py                # Основной код API (FastAPI)
├── dicts.py               # Словари
├── shabda.py              # Склонения
├── ui/
│   └── index.html         # Фронтенд-интерфейс (главная страница)
├── requirements.txt       # Зависимости проекта
├── Dockerfile             # Инструкция для сборки Docker-образа
└── dicts/                 # Папка с базами данных SQLite (*.db)
    ├── amara.db
    ├── shabda.db
    ├── mw.sqlite          # Пример базы для словаря
    └── mwkeys.sqlite      # Пример базы для подсказок (автодополнения)
```


## 🛠️ Локальный запуск (Без Docker)

1. Создайте и активируйте виртуальное окружение:
```Bash
python -m venv venv
source venv/bin/activate  # Для Linux/macOS
# или
venv\Scripts\activate     # Для Windows
```

2. Установите зависимости:
```Bash
pip install -r requirements.txt
```

3. Запустите сервер в режиме разработки (с автоперезагрузкой при изменении кода):
```Bash
uvicorn main:app --reload
```

После этого API будет доступно по адресу: http://127.0.0.1:8000
Интерактивная документация (Swagger UI): http://127.0.0.1:8000/docs

## 🐳 Запуск через Docker (Одиночный контейнер)
1. Сборка Docker-образа:
```Bash
docker build -t sanskrit-api .
```

2. Запуск контейнера:
```Bash
docker run -d -p 8000:8000 --name sanskrit_api_container sanskrit-api
```

## 📡 Основные Эндпоинты API

Все эндпоинты возвращают HTTP-статус 201 Created для сохранения обратной совместимости со старой версией клиента.
* `GET /` — Главная страница (веб-интерфейс).
* `GET /transliterate?term=jala&output=slp1` — Транслитерация строки (поддерживает slp1, devanagari, iast, hk).
* `GET /suggest?dict=mw&term=jala&input=slp1` — Получение подсказок (автодополнение слов) для строки поиска.
* `GET /search?dict=mw&term=jala` — Поиск слова `jala`.
* `GET /shabda?term=jala&linga={P,S,N}` — Поиск грамматических форм слова `jala` (Shabda).
