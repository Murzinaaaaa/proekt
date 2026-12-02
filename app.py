from flask import Flask, render_template
from models import db, User, Project, Task, Comment

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///crm.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

@app.route("/")
def index():
    stats = {
        "users": User.query.count(),
        "projects": Project.query.count(),
        "tasks": Task.query.count(),
        "comments": Comment.query.count(),
    }
    recent_tasks = Task.query.limit(5).all()
    return render_template("index.html", stats=stats, recent_tasks=recent_tasks)

if __name__ == "__main__":
    with app.app_context():
        db.create_all() # Создаем таблицы, если их нет
    app.run(debug=True, port=5000)