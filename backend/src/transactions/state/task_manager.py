from typing import List, Dict
from datetime import datetime, timezone
from uuid import uuid4
from transactions.schemas import Task

class TaskManager:
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance    
    
    def __init__(self):
        self.tasks: List[Task] = []

    def add_task(self, name: str, status: str = "pending", metadata: Dict | None = None) -> Task:
        task = Task(
            id=uuid4().hex,
            name=name,
            status="pending",
            created_at=datetime.now(timezone.utc),
            metadata=metadata or {},
        )
        self.tasks.append(task)
        return task

    def update_status(self, task_id: str, status: str):
        for task in self.tasks:
            if task.id == task_id:
                task.status = status
                task.updated_at = datetime.now(timezone.utc)
                return task
        return None
    
    def all(self) -> List[Task]:
        return self.tasks

    def get(self, task_id: str) -> Task | None:
        return next((t for t in self.tasks if t.id == task_id), None)

    def clear(self):
        self.tasks.clear()

# Singleton instance to import elsewhere
task_manager = TaskManager()
