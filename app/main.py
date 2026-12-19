from fastapi import FastAPI

app = FastAPI(
    title="Task Management API",
    description="A REST API for managing tasks",
    version="1.0.0"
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