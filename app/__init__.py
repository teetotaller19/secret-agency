from flask import Flask

from app.routes import main


# Фабрика создания и настройки Flask-приложения
def create_app():
    app = Flask(__name__)
    app.register_blueprint(main)

    return app