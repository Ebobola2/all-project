# database.py
import sqlite3
from config import DB_PATH


def get_connection():
    """Вернуть соединение с БД. Row factory даёт доступ к полям по имени."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # позволяет row['field_name']
    return conn


def init_db():
    """Создать таблицу если её нет. Вызывается при первом запуске."""
    conn = get_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS motorcycles (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            brand        TEXT    NOT NULL,
            model        TEXT    NOT NULL,
            year         INTEGER NOT NULL,
            engine_cc    INTEGER NOT NULL,
            owner_name   TEXT    NOT NULL,
            district     TEXT    NOT NULL DEFAULT 'Алматинский',
            status       TEXT    NOT NULL DEFAULT 'active',
            note         TEXT,
            created_at   TEXT    DEFAULT (datetime('now', 'localtime'))
        )
    ''')
    conn.commit()
    conn.close()


# ── CRUD-функции ────────────────────────────────────────────────────────────

def get_all_motos():
    """Получить все записи, сортировка по дате добавления (новые первые)."""
    conn = get_connection()
    items = conn.execute(
        'SELECT * FROM motorcycles ORDER BY created_at DESC'
    ).fetchall()
    conn.close()
    return items


def add_moto(brand, model, year, engine_cc, owner_name, district, status, note):
    """Добавить новый мотоцикл. Параметризованный запрос — защита от SQL-инъекций."""
    conn = get_connection()
    conn.execute(
        '''INSERT INTO motorcycles
           (brand, model, year, engine_cc, owner_name, district, status, note)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
        (brand, model, year, engine_cc, owner_name, district, status, note)
        # ← никогда не форматировать строкой!
    )
    conn.commit()
    conn.close()


def delete_moto(moto_id):
    """Удалить мотоцикл по ID."""
    conn = get_connection()
    conn.execute('DELETE FROM motorcycles WHERE id = ?', (moto_id,))
    conn.commit()
    conn.close()


def toggle_status(moto_id):
    """Переключить статус active ↔ inactive."""
    conn = get_connection()
    conn.execute(
        "UPDATE motorcycles SET status = CASE WHEN status='active' THEN 'inactive' ELSE 'active' END WHERE id = ?",
        (moto_id,)
    )
    conn.commit()
    conn.close()


def get_stats():
    """Вернуть агрегированную статистику для страницы /stats."""
    conn = get_connection()

    total   = conn.execute('SELECT COUNT(*) FROM motorcycles').fetchone()[0]
    active  = conn.execute("SELECT COUNT(*) FROM motorcycles WHERE status='active'").fetchone()[0]
    avg_cc  = conn.execute('SELECT ROUND(AVG(engine_cc), 0) FROM motorcycles').fetchone()[0] or 0
    avg_year= conn.execute('SELECT ROUND(AVG(year), 0) FROM motorcycles').fetchone()[0] or 0

    # Разбивка по районам Астаны
    by_district = conn.execute('''
        SELECT district, COUNT(*) as cnt
        FROM motorcycles
        GROUP BY district
        ORDER BY cnt DESC
    ''').fetchall()

    # Разбивка по маркам
    by_brand = conn.execute('''
        SELECT brand, COUNT(*) as cnt
        FROM motorcycles
        GROUP BY brand
        ORDER BY cnt DESC
        LIMIT 5
    ''').fetchall()

    # Разбивка по объёму двигателя (категории)
    by_engine = conn.execute('''
        SELECT
            CASE
                WHEN engine_cc < 250  THEN 'до 250cc'
                WHEN engine_cc < 500  THEN '250–499cc'
                WHEN engine_cc < 1000 THEN '500–999cc'
                ELSE '1000cc+'
            END AS category,
            COUNT(*) as cnt
        FROM motorcycles
        GROUP BY category
        ORDER BY cnt DESC
    ''').fetchall()

    conn.close()
    return {
        'total':       total,
        'active':      active,
        'inactive':    total - active,
        'avg_cc':      int(avg_cc),
        'avg_year':    int(avg_year),
        'by_district': by_district,
        'by_brand':    by_brand,
        'by_engine':   by_engine,
    }
