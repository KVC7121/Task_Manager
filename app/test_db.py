from app.database import SessionLocal
from app.models import Task

db = SessionLocal()

try:
    new_task = Task(
        title="Learn SQLAlchemy",
        description="Practice database integration",
        status="pending",
        priority="high"
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    print("Inserted task:", new_task.id, new_task.title)

    tasks = db.query(Task).all()

    for task in tasks:
        print(task.id, task.title, task.status, task.priority)

finally:
    db.close()