from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field
from typing import Literal
from fastapi import Depends
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models import Task, User
from app.schemas import UserCreate, UserResponse
from app.security import hash_password


class TaskCreate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str | None= Field(default=None,max_length = 500)
    status: Literal["pending", "in_progress", "completed"] = "pending"
    priority: Literal["low", "medium", "high"] = "medium"
    due_date: datetime | None = None

class TaskUpdate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str | None= Field(default=None,max_length = 500)
    status: Literal["pending", "in_progress", "completed"] = "pending"
    priority: Literal["low", "medium", "high"] = "medium"
    due_date: datetime | None = None



class TaskPatch(BaseModel):
    title: str | None = Field(default=None,min_length=3, max_length=100)
    description: str | None= Field(default=None,max_length = 500)
    status: Literal["pending", "in_progress", "completed"] | None=None
    priority: Literal["low", "medium", "high"] | None=None
    due_date: datetime | None = None

class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None
    status: Literal["pending", "in_progress", "completed"]
    priority: Literal["low", "medium", "high"]
    due_date: datetime | None = None


app = FastAPI(
    title="Task Management API",
    description="A REST API for managing tasks",
    version="1.0.1"
)

tasks = [
    {
        "id": 1,
        "title": "Learn FastAPI",
        "description": None,
        "status": "pending",
        "priority": "medium"
    },
    {
        "id": 2,
        "title": "Practice SQL",
        "description": None,
        "status": "completed",
        "priority": "high"
    },
    {
        "id": 3,
        "title": "Build API",
        "description": None,
        "status": "pending",
        "priority": "high"
    }
]

@app.get("/tasks",response_model=list[TaskResponse])
def get_tasks(db: Session = Depends(get_db)):
    tasks = db.query(Task).all()
    return tasks

@app.get("/tasks/search",response_model=list[TaskResponse])
def search_tasks(keyword: str):
    return [task for task in tasks if keyword.lower() in task["title"].lower()]

@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db)):

    task = db.query(Task).filter(Task.id == task_id).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return task

@app.get("/")
def home():
    return {"message": "Task Management API is running!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/about")
def about():
    return {
             "name": "TASK MANAGEMENT API",
            "version": "1.0.1",
            "description":"This is an initial build of task management API."
            
        }

@app.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED
)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):

    new_task = Task(**task.model_dump())

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    updated_task: TaskUpdate,
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    task.title = updated_task.title
    task.description = updated_task.description
    task.status = updated_task.status
    task.priority = updated_task.priority

    db.commit()
    db.refresh(task)

    return task



@app.patch("/tasks/{task_id}", response_model=TaskResponse)
def patch_task(
    task_id: int,
    updated_task: TaskPatch,
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    update_data = updated_task.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task

@app.delete("/tasks/{task_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id:int,db: Session=Depends(get_db)):
    task=db.query(Task).filter(Task.id==task_id).first()

    if task==None:
        raise HTTPException(
            status_code=404,
            detail=f"Task with ID {task_id} not found"
        ) 

    db.delete(task)
    db.commit() 

    return Response(status_code=status.HTTP_204_NO_CONTENT)         

@app.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(
        (User.username == user_data.username) |
        (User.email == user_data.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username or email already registered"
        )

    hashed_password = hash_password(user_data.password)

    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user