from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app import crud, models
from app.database import Base, engine, get_db
from app.schemas import TaskCreate, TaskResponse, TaskStatus, TaskUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Task Management API",
    description=(
        "A single-user REST API for creating, tracking, filtering, "
        "sorting, updating, and deleting tasks."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

DatabaseSession = Annotated[Session, Depends(get_db)]


@app.get("/", tags=["Health"])
def root():
    return {"message": "Task Management API is running", "docs": "/docs"}


@app.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Tasks"],
    summary="Create a task",
)
def create_task(task_data: TaskCreate, db: DatabaseSession):
    return crud.create_task(db, task_data)


@app.get(
    "/tasks",
    response_model=list[TaskResponse],
    tags=["Tasks"],
    summary="List, filter, and sort tasks",
)
def read_tasks(
    db: DatabaseSession,
    task_status: Annotated[
        TaskStatus | None, Query(alias="status", description="Filter by task status")
    ] = None,
    sort: Annotated[
        str, Query(description="Sort by due_date, created_at, title, or priority. Prefix with - for descending.")
    ] = "created_at",
):
    return crud.list_tasks(db, status=task_status, sort=sort)


@app.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    tags=["Tasks"],
    summary="Get one task",
)
def read_task(task_id: int, db: DatabaseSession):
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.put(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    tags=["Tasks"],
    summary="Update a task",
)
def edit_task(task_id: int, task_data: TaskUpdate, db: DatabaseSession):
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    try:
        return crud.update_task(db, task, task_data)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    tags=["Tasks"],
    summary="Delete a task",
)
def remove_task(task_id: int, db: DatabaseSession):
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    crud.delete_task(db, task)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
