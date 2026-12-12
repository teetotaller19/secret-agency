from flask import Blueprint

# Создание Blueprint для основных маршрутов приложения
main = Blueprint("main", __name__)

# Главная страница агентства
@main.route("/")
def index():
    return "Welcome to Black Veil Agency!"