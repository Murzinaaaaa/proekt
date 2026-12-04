from flask import Blueprint, jsonify, request
from models import Task, Project

api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/tasks')
def get_tasks():
    """Получить список задач с фильтрами и пагинацией"""

    # Параметры из URL
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    if per_page > 50:
        per_page = 50

    query = Task.query

    # Фильтр по статусу (?status=todo)
    status = request.args.get('status')
    if status:
        if status not in ['todo', 'in_progress', 'done']:
            return jsonify({'error': 'Неверный статус'}), 400
        query = query.filter_by(status=status)

    # Фильтр по проекту (?project_id=1)
    project_id = request.args.get('project_id', type=int)
    if project_id:
        query = query.filter_by(project_id=project_id)

    # Пагинация
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    tasks_list = []
    for task in pagination.items:
        tasks_list.append({
            'id': task.id,
            'title': task.title,
            'status': task.status,
            'project_id': task.project_id
        })

    return jsonify({
        'tasks': tasks_list,
        'page': page,
        'per_page': per_page,
        'total': pagination.total,
        'pages': pagination.pages
    })


@api_bp.route('/projects')
def get_projects():
    """Получить список проектов"""

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    if per_page > 50:
        per_page = 50

    pagination = Project.query.paginate(page=page, per_page=per_page, error_out=False)

    projects_list = []
    for project in pagination.items:
        projects_list.append({
            'id': project.id,
            'name': project.name
        })

    return jsonify({
        'projects': projects_list,
        'page': page,
        'per_page': per_page,
        'total': pagination.total,
        'pages': pagination.pages
    })