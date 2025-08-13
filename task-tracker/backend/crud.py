from __future__ import annotations

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models
from .schemas import TaskCreate, TaskUpdate


def create_task(db: Session, task_in: TaskCreate) -> models.Task:
    task = models.Task(
        title=task_in.title,
        description=task_in.description,
        priority=task_in.priority,
        due_date=task_in.due_date,
        completed=False,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_task(db: Session, task_id: int) -> Optional[models.Task]:
    return db.get(models.Task, task_id)


def list_tasks(db: Session) -> List[models.Task]:
    statement = select(models.Task).order_by(models.Task.created_at.desc())
    return list(db.scalars(statement).all())


def update_task(db: Session, task: models.Task, task_in: TaskUpdate) -> models.Task:
    for field_name, value in task_in.model_dump(exclude_unset=True).items():
        setattr(task, field_name, value)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: models.Task) -> None:
    db.delete(task)
    db.commit()


def toggle_task_completion(db: Session, task: models.Task) -> models.Task:
    task.completed = not task.completed
    db.add(task)
    db.commit()
    db.refresh(task)
    return task