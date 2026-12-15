
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, status, Request
from sqlalchemy.orm import Session

from database import (
    Base,
    create_database_engine,
    create_session_factory,
    get_database_url,
)
from models import Task as TaskModel
from schemas import TaskCreate, TaskResponse


# DATABASE DEPENDENCY
def get_db(request: Request):
    SessionLocal = request.app.state.SessionLocal

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# APPLICATION FACTORY
def create_app(database_url: str | None = None, engine=None):

    @asynccontextmanager
    async def lifespan(app: FastAPI):

        # Use the supplied engine or create one from the database URL
        app_engine = engine

        if app_engine is None:
            url = database_url or get_database_url()
            app_engine = create_database_engine(url)

        SessionLocal = create_session_factory(app_engine)

        app.state.engine = app_engine
        app.state.SessionLocal = SessionLocal

        # Create database tables
        Base.metadata.create_all(bind=app_engine)

        yield

        # Dispose only engines created by this application
        if engine is None:
            app_engine.dispose()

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

    return app


# DEVELOPMENT APPLICATION
app = create_app()
