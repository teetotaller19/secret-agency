from app import create_app

# Создание экземпляра приложения Flask
app = create_app()

# Запуск сервера разработки
if __name__ == "__main__":
    app.run(debug=True)
