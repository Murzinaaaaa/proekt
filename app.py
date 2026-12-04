from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, current_user
from models import db, User, Project, Task, Comment
from api import api_bp

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///crm.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.secret_key = "my-secret-key-123"

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def admin_only(func):
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Сначала войдите в систему', 'error')
            return redirect(url_for('login'))
        if not current_user.is_admin():
            flash('Доступ запрещён!', 'error')
            return redirect(url_for('index'))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper


def login_needed(func):
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Сначала войдите в систему', 'error')
            return redirect(url_for('login'))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper


@app.route("/")
def index():
    stats = {
        "users": User.query.count(),
        "projects": Project.query.count(),
        "tasks": Task.query.count(),
        "comments": Comment.query.count(),
    }
    return render_template("index.html", stats=stats)


@app.route("/register", methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        if User.query.filter_by(username=username).first():
            flash('Имя занято', 'error')
            return redirect(url_for('register'))

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash('Регистрация успешна!', 'success')
        return redirect(url_for('login'))

    return render_template("register.html")


@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            flash(f'Привет, {user.username}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Неверное имя или пароль', 'error')

    return render_template("login.html")


@app.route("/logout")
def logout():
    logout_user()
    flash('Вы вышли из системы', 'success')
    return redirect(url_for('login'))


@app.route("/users")
@login_needed
def users_page():
    users = User.query.all()
    return render_template("users.html", users=users)


@app.route("/admin")
@admin_only
def admin_page():
    users = User.query.all()
    return render_template("admin.html", users=users)


@app.route("/admin/delete/<int:user_id>")
@admin_only
def admin_delete(user_id):
    user = User.query.get(user_id)
    if user and user.role != 'admin':
        db.session.delete(user)
        db.session.commit()
        flash(f'Пользователь {user.username} удалён', 'success')
    return redirect(url_for('admin_page'))


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Не найдено'}), 404


@app.errorhandler(403)
def forbidden(error):
    return jsonify({'error': 'Доступ запрещён'}), 403


app.register_blueprint(api_bp)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', email='admin@crm.pro', role='admin')
            admin.set_password('admin123')
            db.session.add(admin)

            user = User(username='ivan', email='ivan@crm.pro', role='user')
            user.set_password('user123')
            db.session.add(user)
            db.session.commit()

            p = Project(name='Мой проект')
            db.session.add(p)
            db.session.commit()

            t = Task(title='Первая задача', status='todo', project_id=p.id, assignee_id=user.id)
            db.session.add(t)
            db.session.commit()

            print('Готово! Админ: admin / admin123')

    app.run(debug=True, port=5000)