import random
import re

from flask import Blueprint, jsonify, redirect, render_template, request, url_for

from app.extensions import db
from app.models import Agent

# Создание Blueprint для основных маршрутов приложения
main = Blueprint("main", __name__)


# Получение и нормализация данных формы агента
def get_agent_form_data():
    return {
        "codename": request.form.get("codename", "").strip(),
        "phone": request.form.get("phone", "").strip(),
        "email": request.form.get("email", "").strip(),
        "access_level": request.form.get("access_level", "").strip()
    }


# Серверная валидация данных агента
def validate_agent_data(codename, phone, email, access_level):
    # Проверка заполненности обязательных полей
    if not codename or not phone or not email or not access_level:
        return "All fields are required."

    # Проверка допустимой длины полей
    if len(codename) > 100 or len(phone) > 16 or len(email) > 100:
        return "Maximum field length exceeded."

    # Проверка формата телефонного номера
    if not re.fullmatch(r"\+?[0-9]+", phone):
        return "Invalid phone number."

    # Проверка формата электронной почты
    email_pattern = r"[^@\s]+@[^@\s]+\.[^@\s]+"

    if not re.fullmatch(email_pattern, email):
        return "Invalid email address."

    # Проверка допустимого уровня доступа
    if access_level not in ["1", "2", "3", "4", "5"]:
        return "Invalid access level."

    return None


# Генерация случайного кодового имени агента
def generate_codename():
    adjectives = [
        'Black',
        'Crimson',
        'Dark',
        'Frozen',
        'Ghostly',
        'Golden',
        'Hidden',
        'Phantom',
        'Silent',         
        'Silver',
    ]
    nouns = [
        'Cobra',
        'Falcon',
        'Hawk',
        'Lynx',
        'Panther',
        'Raven',
        'Scorpion',
        'Tiger',
        'Viper',
        'Wolf',
    ]

    return f"{random.choice(adjectives)} {random.choice(nouns)}"


# Главная страница агентства
@main.route("/")
def index():
    # Получение и нормализация поискового запроса
    search = request.args.get("search", "").strip()
    # Получение уровня доступа из параметров запроса
    access_level = request.args.get("access_level", type=int)

    # Нормализация недопустимого уровня доступа
    if access_level not in range(1, 6):
        access_level = None

    # Формирование базового запроса на получение агентов
    query = db.select(Agent)

    # Фильтрация агентов по кодовому имени
    if search:
        query = query.where(Agent.codename.ilike(f"%{search}%"))

    # Фильтрация агентов по уровню доступа
    if access_level is not None:
        query = query.where(Agent.access_level == access_level)

    # Выполнение сформированного запроса к базе данных
    agents = db.session.scalars(query).all()

    return render_template(
        "index.html",
        agents=agents,
        search=search,
        access_level=access_level,
    )


# Получение случайного кодового имени агента
@main.route("/generate-codename")
def generate_codename_api():
    return jsonify({"codename": generate_codename()})


# Отображение и обработка формы добавления агента
@main.route("/add", methods=["GET", "POST"])
def add_agent():
    # Обработка POST-запроса
    if request.method == "POST":
        # Получение данных формы
        data = get_agent_form_data()

        # Серверная валидация данных агента
        error = validate_agent_data(**data)

        # Отображение формы с сообщением об ошибке валидации
        if error:
            return render_template(
                "add.html",
                error=error,
                **data
            ), 400

        # Создание объекта нового агента
        # noinspection PyArgumentList
        new_agent = Agent(
            codename=data["codename"],
            phone=data["phone"],
            email=data["email"],
            access_level=int(data["access_level"]),
        )
        # Добавление нового агента в сессию базы данных
        db.session.add(new_agent)
        # Сохранение изменений в базе данных
        db.session.commit()
        # Перенаправление на главную страницу после успешного сохранения агента
        return redirect(url_for("main.index"))

    # Отображение формы добавления агента
    return render_template("add.html")


# Отображение индивидуального досье агента
@main.route("/agent/<int:agent_id>")
def agent_detail(agent_id):
    # Получение агента из базы данных по идентификатору
    agent = db.get_or_404(Agent, agent_id)

    # Отображение индивидуального досье
    return render_template("agent_detail.html", agent=agent)


# Отображение и обработка формы редактирования агента
@main.route("/edit/<int:agent_id>", methods=["GET", "POST"])
def edit_agent(agent_id):
    # Получение агента из базы данных по идентификатору
    agent = db.get_or_404(Agent, agent_id)

    # Обработка POST-запроса
    if request.method == "POST":
        # Получение данных формы
        data = get_agent_form_data()

        # Серверная валидация данных агента
        error = validate_agent_data(**data)

        # Отображение формы с сообщением об ошибке валидации
        if error:
            return render_template(
                "edit.html",
                agent=agent,
                error=error,
                **data
            ), 400

        # Обновление данных существующего агента
        agent.codename = data["codename"]
        agent.phone = data["phone"]
        agent.email = data["email"]
        agent.access_level = int(data["access_level"])
        # Сохранение изменений в базе данных
        db.session.commit()
        # Перенаправление в индивидуальное досье после сохранения
        return redirect(url_for("main.agent_detail", agent_id=agent.id))

    # Отображение формы редактирования агента
    return render_template(
        "edit.html",
        agent=agent,
        codename=agent.codename,
        phone=agent.phone,
        email=agent.email,
        access_level=str(agent.access_level),
    )


# Удаление агента
@main.route("/delete/<int:agent_id>", methods=["POST"])
def delete_agent(agent_id):
    # Получение агента из базы данных по идентификатору
    agent = db.get_or_404(Agent, agent_id)
    # Удаление агента из базы данных
    db.session.delete(agent)
    # Сохранение изменений в базе данных
    db.session.commit()

    # Перенаправление на главную страницу после удаления
    return redirect(url_for("main.index"))