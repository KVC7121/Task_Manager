from sqlalchemy import Column, Integer, String, Text
from app.database import Base
from sqlalchemy import DateTime
from sqlalchemy import CheckConstraint


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(20), nullable=False,default="pending",index=True)
    priority = Column(String(10), nullable=False, default="medium")
    due_date = Column(DateTime, nullable=True)

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'in_progress', 'completed')",
            name="check_task_status"
        ),
        CheckConstraint(
            "priority IN ('low', 'medium', 'high')",
            name="check_task_priority"
        ),
    )