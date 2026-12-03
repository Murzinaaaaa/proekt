from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """Пользователь сайта"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)  # хэш пароля, не сам пароль!
    role = db.Column(db.String(20), default='user')  # 'admin' или 'user'

    def set_password(self, password):
        """Превращаем пароль в хэш (необратимо)"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Проверяем: совпадает ли введённый пароль с хэшем"""
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        """Админ ли этот пользователь?"""
        return self.role == 'admin'


class Project(db.Model):
    """Проект"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)


class Task(db.Model):
    """Задача"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), default='todo')  # todo, in_progress, done
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'))


class Comment(db.Model):
    """Комментарий"""
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'))