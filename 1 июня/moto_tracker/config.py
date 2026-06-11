# config.py
import os

# Название приложения
APP_NAME     = 'МотоАстана — Трекер мотоциклов'

# База данных
DB_NAME      = 'moto.db'
DB_PATH      = os.path.join(os.path.dirname(__file__), DB_NAME)

# Flask
SECRET_KEY   = 'astana-moto-secret-2024-замените-перед-деплоем'
DEBUG        = True
