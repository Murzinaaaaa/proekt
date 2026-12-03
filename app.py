<<<<<<< HEAD
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Project, Task, Comment

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///crm.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.secret_key = "my-secret-key-123"  # нужно для сессий и flash-сообщений

# Инициализируем базу данных
db.init_app(app)

# Настраиваем систему входа (Flask-Login)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'  # куда отправлять, если не вошёл


@login_manager.user_loader
def load_user(user_id):
    """Загружаем пользователя по ID из базы (для сессии)"""
    return User.query.get(int(user_id))


# ==================== ДЕКОРАТОРЫ (ПРОВЕРКА ПРАВ) ====================

def admin_only(func):
    """Декоратор: только админ может зайти на эту страницу"""
    def wrapper(*args, **kwargs):
        # 1. Сначала проверяем — вошёл ли пользователь вообще
        if not current_user.is_authenticated:
            flash('Сначала войдите в систему', 'error')
            return redirect(url_for('login'))
        # 2. Потом проверяем — админ ли он
        if not current_user.is_admin():
            flash('Доступ запрещён! Это только для админов', 'error')
            return redirect(url_for('index'))
        # 3. Если всё ок — пускаем
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper


def login_needed(func):
    """Декоратор: только вошедший пользователь может зайти"""
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Сначала войдите в систему', 'error')
            return redirect(url_for('login'))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper


# ==================== СТРАНИЦЫ ====================

@app.route("/")
def index():
    """Главная страница — дашборд"""
    stats = {
        "users": User.query.count(),
        "projects": Project.query.count(),
        "tasks": Task.query.count(),
        "comments": Comment.query.count(),
    }
    return render_template("index.html", stats=stats)


@app.route("/register", methods=['GET', 'POST'])
def register():
    """Регистрация нового пользователя"""
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        # Проверяем — не занят ли имя
        if User.query.filter_by(username=username).first():
            flash('Такое имя уже занято', 'error')
            return redirect(url_for('register'))

        # Создаём пользователя
        user = User(username=username, email=email)
        user.set_password(password)  # сохраняем хэш, а не пароль!
        db.session.add(user)
        db.session.commit()

        flash('Регистрация успешна! Теперь войдите', 'success')
        return redirect(url_for('login'))

    return render_template("register.html")


@app.route("/login", methods=['GET', 'POST'])
def login():
    """Вход в систему"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # Ищем пользователя по имени
        user = User.query.filter_by(username=username).first()

        # Проверяем пароль
        if user and user.check_password(password):
            login_user(user)  # сервер запоминает пользователя (создаёт cookie)
            flash(f'Привет, {user.username}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Неверное имя или пароль', 'error')

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Выход из системы"""
    logout_user()  # сервер забывает пользователя (удаляет cookie)
    flash('Вы вышли из системы', 'success')
    return redirect(url_for('login'))


@app.route("/users")
@login_needed  # только вошедшие
def users_page():
    """Список пользователей"""
    users = User.query.all()
    return render_template("users.html", users=users)


@app.route("/admin")
@admin_only  # только админы!
def admin_page():
    """Админ-панель"""
    users = User.query.all()
    return render_template("admin.html", users=users)


@app.route("/admin/delete/<int:user_id>")
@admin_only  # только админы могут удалять
def admin_delete(user_id):
    """Удалить пользователя (только админ)"""
    user = User.query.get(user_id)
    if user and user.role != 'admin':  # админа удалить нельзя
        db.session.delete(user)
        db.session.commit()
        flash(f'Пользователь {user.username} удалён', 'success')
    return redirect(url_for('admin_page'))


# ==================== ЗАПУСК ====================

if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        # Если нет админа — создаём
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', email='admin@crm.pro', role='admin')
            admin.set_password('admin123')
            db.session.add(admin)

            # Обычный пользователь
            user = User(username='ivan', email='ivan@crm.pro', role='user')
            user.set_password('user123')
            db.session.add(user)

            # Проекты и задачи
            p = Project(name='Мой проект')
            db.session.add(p)
            db.session.commit()

            t = Task(title='Первая задача', project_id=p.id)
            db.session.add(t)
            db.session.commit()

            print('База создана! Админ: admin / admin123')

=======
from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
>>>>>>> 7ecb5c28e3f36207dd8b67ca28b09f83e87ff469
    app.run(debug=True, port=5000)