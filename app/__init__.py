from flask import Flask

from app.extensions import db
from app.models import Agent  # noqa: F401
from app.routes import main


# Фабрика создания и настройки Flask-приложения
def create_app():
    app = Flask(__name__)

    # Настройка подключения к базе данных SQLite
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///agency.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Инициализация расширений
    db.init_app(app)

    # Регистрация Blueprint
    app.register_blueprint(main)

    # Создание отсутствующих таблиц базы данных
    with app.app_context():
        db.create_all()

    return app