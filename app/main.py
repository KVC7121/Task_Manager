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
from app.schemas import UserLogin
from app.security import verify_password, create_access_token,decode_access_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.models import User
from fastapi import Query

bearer_scheme = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user_id = payload.get("sub")

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user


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

sort_columns = {
    "id": Task.id,
    "title": Task.title,
    "priority": Task.priority,
    "status": Task.status,
    "due_date": Task.due_date
}

@app.get("/tasks", response_model=list[TaskResponse])
def get_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    status: str| None=None,
    priority: str | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    sort_by: str =Query(default = "id"),
    order: str = Query(default = "asc") 
):
    tasks = db.query(Task).filter(
        Task.user_id == current_user.id,
    )

    if status is not None:
        tasks=tasks.filter(Task.status==status)

    if priority is not None:
        tasks=tasks.filter(Task.priority==priority)

    if sort_by not in sort_columns:
        raise HTTPException(
            status_code=422,
            detail="Invalid sort_by value"
        )

    if order.lower() not in ["asc", "desc"]:
        raise HTTPException(
            status_code=422,
            detail="Invalid order value"
        )

    if order.lower() == "desc":
        tasks = tasks.order_by(sort_columns[sort_by].desc())
    else:
        tasks = tasks.order_by(sort_columns[sort_by].asc())

    tasks=tasks.offset(skip)
    tasks=tasks.limit(limit)

    return tasks.all()
    # return tasks.offset(skip).limit(limit).all()

@app.get("/tasks/search",response_model=list[TaskResponse])
def search_tasks(keyword: str):
    return [task for task in tasks if keyword.lower() in task["title"].lower()]

@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user.id
    ).first()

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

@app.post("/tasks", response_model=TaskResponse, status_code=201)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_task = Task(
        **task.model_dump(),
        user_id=current_user.id
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    updated_task: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user.id
    ).first()

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    task.title = updated_task.title
    task.description = updated_task.description
    task.status = updated_task.status
    task.priority = updated_task.priority
    task.due_date = updated_task.due_date

    db.commit()
    db.refresh(task)

    return task



@app.patch("/tasks/{task_id}", response_model=TaskResponse)
def patch_task(
    task_id: int,
    updated_task: TaskPatch,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user.id
    ).first()

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = updated_task.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task



@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user.id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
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

@app.post("/auth/login")
def login_user(user_data: UserLogin, db: Session = Depends(get_db)):

    user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(user_data.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@app.get("/auth/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user