from sqlalchemy import asc, desc, select
from sqlalchemy.orm import Session

from app.models import Task, TaskStatus
from app.schemas import TaskCreate, TaskUpdate


STATUS_ORDER = {
    TaskStatus.PENDING: 0,
    TaskStatus.IN_PROGRESS: 1,
    TaskStatus.DONE: 2,
}


def create_task(db: Session, task_data: TaskCreate) -> Task:
    task = Task(**task_data.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_task(db: Session, task_id: int) -> Task | None:
    return db.get(Task, task_id)


def list_tasks(
    db: Session,
    status: TaskStatus | None = None,
    sort: str = "created_at",
) -> list[Task]:
    statement = select(Task)
    if status is not None:
        statement = statement.where(Task.status == status)

    # Only known columns and directions are accepted; user input is never
    # interpolated into SQL.
    sort_options = {
        "due_date": Task.due_date,
        "created_at": Task.created_at,
        "title": Task.title,
        "priority": Task.priority,
    }
    sort_key = sort.lstrip("-")
    if sort_key not in sort_options:
        sort_key = "created_at"

    column = sort_options[sort_key]
    statement = statement.order_by(
        (desc(column) if sort.startswith("-") else asc(column)).nullslast()
    )
    return list(db.scalars(statement).all())


def update_task(db: Session, task: Task, changes: TaskUpdate) -> Task:
    update_data = changes.model_dump(exclude_unset=True)

    if "status" in update_data and update_data["status"] is not None:
        current = task.status
        requested = update_data["status"]
        # Workflow is forward-only: pending -> in_progress -> done.
        if STATUS_ORDER[requested] < STATUS_ORDER[current]:
            raise ValueError("Task status cannot move backwards in the workflow.")

    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()
