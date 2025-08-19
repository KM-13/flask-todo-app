from flask import Blueprint, render_template, request, redirect, url_for
from sqlalchemy import asc, nulls_last
from .models import Task
from datetime import datetime, date
from . import db


main = Blueprint('main', __name__)

@main.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        task_content = request.form['content']
        due_date_str = request.form.get('due_date')
        due_date = datetime.strptime(due_date_str, '%Y-%m-%d') if due_date_str else None
        
        if task_content:
            new_task = Task(content=task_content, due_date=due_date)
            db.session.add(new_task)
            db.session.commit()
            return redirect(url_for('main.index'))
    
    filter_param = request.args.get('filter')
    today = date.today()
    
    if filter_param == 'undone':
        tasks = Task.query.filter_by(is_done=False).order_by(nulls_last(asc(Task.due_date))).all()
    elif filter_param == 'today':
        tasks = Task.query.filter(Task.due_date == today).order_by(nulls_last(asc(Task.due_date))).all()
    else:
        tasks = Task.query.order_by(nulls_last(asc(Task.due_date))).all()

    return render_template('index.html', tasks=tasks, now=datetime.now(), filter=filter_param)

@main.route('/delete/<int:id>')
def delete_task(id):
    task_to_delete = Task.query.get_or_404(id)
    db.session.delete(task_to_delete)
    db.session.commit()
    return redirect(url_for('main.index'))

@main.route('/toggle/<int:id>')
def toggle_task(id):
    task = Task.query.get_or_404(id)
    task.is_done = not task.is_done
    db.session.commit()
    return redirect(url_for('main.index'))

