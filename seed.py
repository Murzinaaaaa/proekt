from faker import Faker
from app import app
from models import db, User, Project, Task, Comment

fake = Faker("ru_RU")


def seed_database():
    with app.app_context():
        # Очищаем старую БД и создаем новую
        db.drop_all()
        db.create_all()

        # 1. Создаем пользователей
        manager1 = User(username="anna_m", email="anna@crm.ru", role="manager")
        manager2 = User(username="ivan_m", email="ivan@crm.ru", role="manager")
        exec1 = User(username="petr_dev", email="petr@crm.ru", role="executor")
        exec2 = User(username="elena_qa", email="elena@crm.ru", role="executor")

        db.session.add_all([manager1, manager2, exec1, exec2])
        db.session.commit()

        # 2. Создаем проекты
        proj1 = Project(name="Разработка CRM", description="Создание новой системы", owner=manager1)
        proj2 = Project(name="Мобильное приложение", description="iOS и Android", owner=manager2)

        db.session.add_all([proj1, proj2])
        db.session.commit()

        # 3. Создаем задачи
        task1 = Task(title="Сверстать главную", status="done", project=proj1, assignee=exec1)
        task2 = Task(title="Настроить базу данных", status="in_progress", project=proj1, assignee=exec1)
        task3 = Task(title="Написать тесты", status="todo", project=proj2, assignee=exec2)

        db.session.add_all([task1, task2, task3])
        db.session.commit()

        # 4. Создаем комментарии
        comm1 = Comment(body="Макет готов, можно верстать.", author=manager1, task=task1)
        comm2 = Comment(body="Приступаю к настройке SQLAlchemy.", author=exec1, task=task2)

        db.session.add_all([comm1, comm2])
        db.session.commit()

        print("✅ База данных успешно заполнена тестовыми данными!")


if __name__ == "__main__":
    seed_database()