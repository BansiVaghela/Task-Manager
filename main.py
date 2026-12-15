
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Task as TaskModel
from schemas import TaskCreate, TaskResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create database tables if they don't exist
    Base.metadata.create_all(bind=engine)

    yield


app = FastAPI(
    title="DevOps Task Manager",
    description="A task management API built with FastAPI and PostgreSQL",
    version="1.0.0",
    lifespan=lifespan
)


# CREATE TASK
@app.post(
    "/tasks",
    response_model=dict,
    status_code=status.HTTP_201_CREATED
)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):

    new_task = TaskModel(**task.model_dump())

    try:
        db.add(new_task)
        db.commit()
        db.refresh(new_task)

        return {
            "message": "Task created successfully",
            "task": TaskResponse.model_validate(new_task)
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create task"
        )


# GET ALL TASKS
@app.get("/tasks", response_model=list[TaskResponse])
def get_all_tasks(db: Session = Depends(get_db)):

    return db.query(TaskModel).all()


# GET TASK BY ID
@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db)):

    task = db.query(TaskModel).filter(
        TaskModel.id == task_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return task


# UPDATE TASK
@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task: TaskCreate,
    db: Session = Depends(get_db)
):

    existing_task = db.query(TaskModel).filter(
        TaskModel.id == task_id
    ).first()

    if existing_task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    try:
        for key, value in task.model_dump().items():
            setattr(existing_task, key, value)

        db.commit()
        db.refresh(existing_task)

        return existing_task

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update task"
        )


# DELETE TASK
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):

    task = db.query(TaskModel).filter(
        TaskModel.id == task_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    try:
        db.delete(task)
        db.commit()

        return {
            "message": "Task deleted successfully",
            "id": task_id
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to delete task"
        )
