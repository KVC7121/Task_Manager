from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field
from typing import Literal



class TaskCreate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str | None= Field(default=None,max_length = 500)
    status: Literal["pending", "in_progress", "completed"] = "pending"
    priority: Literal["low", "medium", "high"] = "medium"

class TaskUpdate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str | None= Field(default=None,max_length = 500)
    status: Literal["pending", "in_progress", "completed"] = "pending"
    priority: Literal["low", "medium", "high"] = "medium"



class TaskPatch(BaseModel):
    title: str | None = Field(default=None,min_length=3, max_length=100)
    description: str | None= Field(default=None,max_length = 500)
    status: Literal["pending", "in_progress", "completed"] | None=None
    priority: Literal["low", "medium", "high"] | None=None

class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None
    status: Literal["pending", "in_progress", "completed"]
    priority: Literal["low", "medium", "high"]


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
def get_tasks(status: str = None):
    if status:
        return [task for task in tasks if task["status"] == status]

    return tasks

@app.get("/tasks/search",response_model=list[TaskResponse])
def search_tasks(keyword: str):
    return [task for task in tasks if keyword.lower() in task["title"].lower()]

@app.get("/tasks/{task_id}",response_model=TaskResponse)
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task

    raise HTTPException(
        status_code=404,
        detail=f"Task with ID {task_id} not found"
    )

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

@app.post("/tasks",response_model=TaskResponse,status_code=201)
def create_task(task: TaskCreate):
    new_task = {
        "id": len(tasks) + 1,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "priority": task.priority
    }

    tasks.append(new_task)

    return new_task

@app.put("/tasks/{task_id}",response_model=TaskResponse)
def update_task(task_id: int, updated_task: TaskUpdate):

    for index, task in enumerate(tasks):
        if task["id"] == task_id:
            tasks[index] = {
                "id": task_id,
                **updated_task.model_dump()
            }
            return tasks[index]

    raise HTTPException(
        status_code=404,
        detail=f"Task with ID {task_id} not found"
    )

@app.patch("/tasks/{task_id}",response_model=TaskResponse)
def patch_task(task_id:int,updated_task: TaskPatch):
    for task in tasks:
        if task["id"] == task_id:
            changes = updated_task.model_dump(exclude_unset=True)

            for key, value in changes.items():
                task[key] = value
            return task

    raise HTTPException(
        status_code=404,
        detail=f"Task with ID {task_id} not found"
    )

@app.delete("/tasks/{task_id}")
def delete_task(task_id:int):
    for task in tasks:
        if task_id == task["id"]:
            tasks.remove(task)
            return Response(status_code=status.HTTP_204_NO_CONTENT)

    raise HTTPException(
        status_code=404,
        detail=f"Task with ID {task_id} not found"
    )           