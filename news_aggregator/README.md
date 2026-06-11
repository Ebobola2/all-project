# NewsFlow — Комплексный новостной агрегатор

Flask · SQLite · BeautifulSoup · Machine Learning · APScheduler

## Архитектура проекта

```
URL (RSS) → scraper.py (feedparser/BeautifulSoup)
               ↓
         database.py (SQLite — таблица articles)
               ↓
         classifier.py (TF-IDF + LogisticRegression)
               ↓
         scheduler.py (APScheduler — каждый час)
               ↓
          app.py (Flask — маршруты)
               ↓
        templates/index.html (UI)
```

## Структура файлов

```
news_aggregator/
├── app.py           # Flask-приложение
├── scraper.py       # Скрапинг RSS-лент
├── classifier.py    # ML-классификатор TF-IDF
├── database.py      # SQLite CRUD
├── scheduler.py     # APScheduler автообновление
├── requirements.txt
├── templates/
│   └── index.html   # Jinja2 шаблон
├── static/
│   ├── css/style.css
│   └── js/main.js
├── models/
│   └── classifier.pkl  # Обученная модель
└── screenshots/
```

## Источники новостей

| Источник      | URL                                        |
|---------------|--------------------------------------------|
| BBC News      | https://feeds.bbci.co.uk/news/rss.xml      |
| Hacker News   | https://hnrss.org/frontpage                |
| Reuters       | https://feeds.reuters.com/reuters/topNews  |

## Категории ML

- **технологии** — IT, AI, гаджеты
- **политика** — выборы, правительство, международные отношения
- **спорт** — футбол, NBA, Олимпиада
- **gaming** — игры, esports, консоли
- **бизнес** — рынки, акции, экономика
- **наука** — космос, медицина, исследования

## Установка и запуск

```bash
# 1. Клонировать репозиторий
git clone https://github.com/<username>/news_aggregator.git
cd news_aggregator

# 2. Установить зависимости
pip install -r requirements.txt

# 3. Запустить приложение
python app.py
```

Приложение будет доступно по адресу: http://127.0.0.1:5000

## API

| Endpoint             | Описание                         |
|----------------------|----------------------------------|
| `GET /`              | Главная страница                 |
| `POST /refresh`      | Ручное обновление новостей       |
| `GET /api/articles`  | JSON-список статей               |
| `GET /api/stats`     | Статистика базы данных           |

Параметры `/api/articles`: `?category=технологии&q=AI&limit=20`

## Схема базы данных

```sql
CREATE TABLE articles (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    title     TEXT    NOT NULL,
    url       TEXT    NOT NULL UNIQUE,  -- защита от дублей
    summary   TEXT,
    source    TEXT,
    category  TEXT DEFAULT 'general',
    published TEXT,
    scraped_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## ML Pipeline

1. Текст → `preprocess_text()` — нижний регистр, очистка
2. `TfidfVectorizer(ngram_range=(1,2), max_features=5000)`
3. `LogisticRegression(C=1.0, max_iter=500)`
4. `model.predict([text])` → категория

## Команда

| Роль               | Ответственность                         |
|--------------------|-----------------------------------------|
| Backend Developer  | scraper.py, database.py                 |
| ML Engineer        | classifier.py, обучение модели          |
| Fullstack Developer| app.py, templates, static, scheduler.py |
