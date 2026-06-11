# app.py
from flask import Flask, render_template, request, redirect, url_for, flash
from markupsafe import escape   # для демонстрации XSS-защиты (Часть 3)
from config import APP_NAME, SECRET_KEY, DEBUG
from database import (
    init_db, get_all_motos, add_moto,
    delete_moto, toggle_status, get_stats
)

app = Flask(__name__)
app.secret_key = SECRET_KEY

DISTRICTS = [
    'Алматинский', 'Байконурский', 'Есильский',
    'Сарыарқа', 'Нура', 'Целиноградский'
]
STATUSES = ['active', 'inactive']


# ── Главная страница ─────────────────────────────────────────────────────────
@app.route('/', methods=['GET', 'POST'])
def index():
    """Главная: список мотоциклов + форма добавления."""
    if request.method == 'POST':
        brand      = request.form.get('brand', '').strip()
        model      = request.form.get('model', '').strip()
        year       = request.form.get('year', '').strip()
        engine_cc  = request.form.get('engine_cc', '').strip()
        owner_name = request.form.get('owner_name', '').strip()
        district   = request.form.get('district', 'Алматинский')
        status     = request.form.get('status', 'active')
        note       = request.form.get('note', '').strip()

        errors = []

        if not brand:
            errors.append('Поле «Марка» обязательно.')
        if len(brand) > 100:
            errors.append('Марка не должна превышать 100 символов.')

        if not model:
            errors.append('Поле «Модель» обязательно.')

        if not year.isdigit() or not (1900 <= int(year) <= 2025):
            errors.append('Год должен быть числом от 1900 до 2025.')

        if not engine_cc.isdigit() or not (50 <= int(engine_cc) <= 9999):
            errors.append('Объём двигателя должен быть числом от 50 до 9999 cc.')

        if not owner_name:
            errors.append('Поле «Владелец» обязательно.')

        if district not in DISTRICTS:
            errors.append('Недопустимый район.')

        if status not in STATUSES:
            errors.append('Недопустимый статус.')

        if errors:
            for err in errors:
                flash(err, 'error')
        else:
            add_moto(brand, model, int(year), int(engine_cc),
                     owner_name, district, status, note or None)
            flash(f'Мотоцикл {brand} {model} добавлен!', 'success')

        return redirect(url_for('index'))  # POST → Redirect → GET

    motos = get_all_motos()
    return render_template('index.html',
                           motos=motos,
                           districts=DISTRICTS,
                           app_name=APP_NAME)


# ── Статистика ───────────────────────────────────────────────────────────────
@app.route('/stats')
def stats():
    """Страница /stats: агрегированные данные из БД."""
    data = get_stats()
    return render_template('stats.html', data=data, app_name=APP_NAME)


# ── Удаление (с подтверждением) ──────────────────────────────────────────────
@app.route('/delete/<int:moto_id>', methods=['GET', 'POST'])
def delete(moto_id):
    """GET: страница подтверждения. POST: выполнить удаление."""
    if request.method == 'POST':
        delete_moto(moto_id)
        flash('Мотоцикл удалён из реестра.', 'info')
        return redirect(url_for('index'))
    return render_template('confirm_delete.html',
                           moto_id=moto_id, app_name=APP_NAME)


# ── Переключение статуса ─────────────────────────────────────────────────────
@app.route('/toggle/<int:moto_id>')
def toggle(moto_id):
    """Переключить статус active ↔ inactive."""
    toggle_status(moto_id)
    return redirect(url_for('index'))


# ── XSS-демонстрация ─────────────────────────────────────────────────────────
@app.route('/xss-demo')
def xss_demo():
    """Демонстрация работы escape() из markupsafe."""
    payload = "<script>alert('XSS атака!')</script>"
    unsafe       = payload
    safe_escaped = escape(payload)   # → &lt;script&gt;...
    print(f'Исходная строка:   {payload}')
    print(f'После escape():    {safe_escaped}')
    return render_template('xss_demo.html',
                           unsafe=unsafe,
                           safe_escaped=safe_escaped,
                           app_name=APP_NAME)


if __name__ == '__main__':
    init_db()       # создать таблицу при первом запуске
    app.run(debug=DEBUG)
