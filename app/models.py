from app.extensions import db


# Модель секретного агента
class Agent(db.Model):
    __tablename__ = "agents"

    id = db.Column(db.Integer, primary_key=True)
    codename = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(16), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    access_level = db.Column(db.Integer, nullable=False)

    # Строковое представление объекта для отладки
    def __repr__(self):
        return f"<Agent {self.codename}>"
