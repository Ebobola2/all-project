# scraper.py — скрапер для motorcycle-specs.net
"""
Структура сайта:
  /make/<brand>                    → список моделей
  /make/<brand>/<model>            → список годов выпуска
  /make/<brand>/<model>/<year>     → страница с реальными характеристиками

Стратегия:
  1. get_model_links()  — собрать ссылки на модели со страницы бренда
  2. get_year_links()   — для каждой модели взять первый доступный год
  3. parse_year_page()  — извлечь year, engine_cc, category со страницы года

Поля CSV: make, model, year, engine_cc, category, scraped_at
"""

import re
import requests
import time
import csv
from datetime import datetime
from bs4 import BeautifulSoup

from config import (
    HEADERS, REQUEST_DELAY, TIMEOUT, CSV_FIELDS,
    BRAND_URL_1, SNAPSHOT_1,
)

BASE = 'https://www.motorcycle-specs.net'


# ─────────────────────────────────────────────────────────────
def fetch_page(url: str) -> BeautifulSoup | None:
    """
    Отправить GET-запрос и вернуть объект BeautifulSoup.

    Args:
        url: полный URL страницы.

    Returns:
        BeautifulSoup при успехе, None при ошибке.
    """
    try:
        print(f'[→] GET {url}')
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        r.raise_for_status()
        print(f'[✓] HTTP {r.status_code} | {len(r.text):,} символов')
        time.sleep(REQUEST_DELAY)
        return BeautifulSoup(r.text, 'lxml')
    except requests.exceptions.HTTPError as e:
        print(f'[✗] HTTP ошибка: {e}')
    except requests.exceptions.ConnectionError:
        print(f'[✗] Нет соединения с {url}')
    except requests.exceptions.Timeout:
        print(f'[✗] Таймаут ({TIMEOUT}с) для {url}')
    return None


# ─────────────────────────────────────────────────────────────
def get_model_links(brand_url: str) -> list[dict]:
    """
    Собрать ссылки на страницы моделей со страницы бренда.
    Формат ссылок: /make/<brand>/<model-slug>

    Args:
        brand_url: URL страницы бренда.

    Returns:
        Список {'make', 'model', 'url'}.
    """
    soup = fetch_page(brand_url)
    if soup is None:
        return []

    h1 = soup.find('h1')
    make = h1.get_text(strip=True).replace('Motorcycles', '').strip() if h1 else 'Unknown'

    links = []
    for a in soup.find_all('a', href=True):
        href  = a.get('href', '')
        title = a.get_text(strip=True)
        # /make/<brand>/<model>  — ровно 3 сегмента
        if not re.match(r'^/make/[^/]+/[^/]+$', href):
            continue
        if not title:
            continue
        # Убрать суффикс " specs"
        title = re.sub(r'\s+specs\s*$', '', title, flags=re.IGNORECASE).strip()
        full_url = BASE + href
        links.append({'make': make, 'model': title, 'url': full_url})

    # Дедупликация по URL
    seen, unique = set(), []
    for item in links:
        if item['url'] not in seen:
            seen.add(item['url'])
            unique.append(item)

    print(f'[i] Найдено моделей: {len(unique)} для бренда «{make}»')
    return unique


# ─────────────────────────────────────────────────────────────
def get_year_links(model_url: str) -> list[str]:
    """
    Получить список URL страниц по годам для данной модели.
    Формат ссылок: /make/<brand>/<model>/<year>

    Args:
        model_url: URL страницы модели.

    Returns:
        Список полных URL (отсортированных по убыванию года).
    """
    soup = fetch_page(model_url)
    if soup is None:
        return []

    year_urls = []
    for a in soup.find_all('a', href=True):
        href = a.get('href', '')
        # /make/<brand>/<model>/<year>  — ровно 4 сегмента, последний — число
        if re.match(r'^/make/[^/]+/[^/]+/\d{4}$', href):
            full_url = BASE + href
            if full_url not in year_urls:
                year_urls.append(full_url)

    # Сортировка по году (убывание) — берём самый новый
    year_urls.sort(key=lambda u: int(u.rsplit('/', 1)[-1]), reverse=True)
    return year_urls


# ─────────────────────────────────────────────────────────────
def parse_year_page(url: str) -> dict:
    """
    Извлечь year, engine_cc и category со страницы конкретного года модели.

    Args:
        url: URL страницы вида /make/<brand>/<model>/<year>.

    Returns:
        Словарь {'year', 'engine_cc', 'category'}.
    """
    soup = fetch_page(url)
    if soup is None:
        return {'year': None, 'engine_cc': None, 'category': 'Unknown'}

    data = {'year': None, 'engine_cc': None, 'category': 'Unknown'}

    # Год — из URL (надёжнее всего)
    year_match = re.search(r'/(\d{4})$', url)
    if year_match:
        data['year'] = int(year_match.group(1))

    # Категория — ссылка на /category/... на странице
    cat_link = soup.find('a', href=re.compile(r'^/category/'))
    if cat_link:
        # Текст ссылки — название категории
        cat_text = cat_link.get_text(strip=True)
        if cat_text:
            data['category'] = cat_text

    # Объём двигателя — ищем строку "Displacement" в тексте страницы
    # Паттерн: "999 cc" или "999.8 cc"
    page_text = soup.get_text(' ', strip=True)
    # Сначала ищем рядом со словом Displacement
    disp_match = re.search(
        r'Displacement[^0-9]{0,20}([\d,\.]+)\s*cc', page_text, re.IGNORECASE
    )
    if disp_match:
        cc_raw = disp_match.group(1).replace(',', '')
        try:
            data['engine_cc'] = int(float(cc_raw))
        except ValueError:
            pass

    # Если не нашли через Displacement — ищем любое "NNN cc" на странице
    if data['engine_cc'] is None:
        cc_match = re.search(r'\b(\d{2,4}(?:\.\d)?)\s*cc\b', page_text, re.IGNORECASE)
        if cc_match:
            try:
                data['engine_cc'] = int(float(cc_match.group(1)))
            except ValueError:
                pass

    return data


# ─────────────────────────────────────────────────────────────
def save_to_csv(items: list[dict], filepath: str) -> None:
    """
    Сохранить список записей в CSV.

    Args:
        items:    список словарей.
        filepath: путь к CSV.
    """
    if not items:
        print('[!] Нет данных для сохранения')
        return
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(items)
    print(f'[✓] Сохранено {len(items)} записей → {filepath}')


# ─────────────────────────────────────────────────────────────
def run_scraper(brand_url: str, output_path: str,
                max_models: int = 60) -> list[dict]:
    """
    Главная функция скрапинга.

    Args:
        brand_url:   URL страницы бренда.
        output_path: путь к выходному CSV.
        max_models:  лимит моделей (учебный запуск).

    Returns:
        Список собранных записей.
    """
    scraped_at   = datetime.now().strftime('%Y-%m-%d %H:%M')
    model_links  = get_model_links(brand_url)

    if not model_links:
        print('[!] Список моделей пуст — проверьте URL')
        return []

    model_links = model_links[:max_models]
    print(f'[i] Скрапим {len(model_links)} моделей (лимит={max_models})\n')

    items = []
    for idx, link in enumerate(model_links, start=1):
        print(f'\n[{idx}/{len(model_links)}] {link["make"]} — {link["model"]}')

        # Получаем список годов для модели
        year_urls = get_year_links(link['url'])
        if not year_urls:
            print('    [!] Нет страниц по годам — пропускаем')
            continue

        # Берём только самый новый год (первый после сортировки)
        year_url = year_urls[0]
        details  = parse_year_page(year_url)

        record = {
            'make':       link['make'],
            'model':      link['model'],
            'year':       details.get('year'),
            'engine_cc':  details.get('engine_cc'),
            'category':   details.get('category', 'Unknown'),
            'scraped_at': scraped_at,
        }
        items.append(record)
        print(f'    → year={record["year"]}, cc={record["engine_cc"]}, '
              f'category={record["category"]}')

    save_to_csv(items, output_path)
    return items


# ─────────────────────────────────────────────────────────────
if __name__ == '__main__':
    from config import BRAND_URL_2, SNAPSHOT_2
    data = run_scraper(BRAND_URL_2, SNAPSHOT_2, max_models=60)
    print(f'\n✅ Итого собрано: {len(data)} записей')
    print('\nПервые 3 записи:')
    for row in data[:3]:
        print(row)