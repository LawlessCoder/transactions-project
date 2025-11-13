from fastapi import APIRouter, UploadFile, File
from typing import List
from transactions.processors import StatementProcessor
from transactions.schemas import StatementResult, BatchResult
from transactions.state import task_manager

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.get()
def tasks():
    response = { "tasks": [ { "task_id": task_id, "info": info } for task_id, info in task_manager.all() ] }
    return response

@router.get("/{task_id}")
def get_task_status(task_id: str):
    result = task_manager.get(task_id)
    if not result:
        return { "error": "Task not found or still processing" }
    return result