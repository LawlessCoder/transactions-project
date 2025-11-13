from typing import List, Dict
from io import TextIOWrapper
from fastapi import Request
from fastapi import FastAPI, BackgroundTasks
from fastapi import Depends
from fastapi import UploadFile, File
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from transactions.schemas import TransactionSchema
from transactions.models import TransactionModel
from transactions.database import get_db
from transactions.processors import StatementProcessor
from transactions.schemas import *
from transactions.api.routes import statements, transactions
from transactions.state import task_manager
import uuid

app = FastAPI()
app.include_router(statements.router)
app.include_router(transactions.router)
processor = StatementProcessor()

def process_csv_stream(file: TextIOWrapper, task_id: str):
    import csv
    reader = csv.DictReader(file)
    added_count = 0
    errors: List[Dict] = []

    for i, row in enumerate(reader, start=1):
        try:
            transaction = TransactionSchema(**row)
        except KeyError as e:
            errors.append({"row": i, "error": str(e)})
            continue
        except Exception as e:
            errors.append({"row": i, "error": str(e)})
            continue
        finally:
            added_count += 1
    
    # task_manager[task_id] = { "rows_added": added_count, "errors": errors }

@app.get("/hello")
async def hello(request: Request):
    return { "message": "Hello, world!" }

@app.post("/upload-csv")
async def upload_csv(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        message = { "error": "Only CSV files are allowed" }
        response = JSONResponse(
            content=message,
            status_code=415
        )
    else:
        task_id = str(uuid.uuid4())
        wrapper = TextIOWrapper(file.file, encoding="utf-8")
        background_tasks.add_task(lambda: process_csv_stream(wrapper, task_id))
        
        message = { "message": f"Processing CSV {file.filename}", "task_id": task_id }
        response = JSONResponse(
            content=message,
            status_code=202
        )

    return response
 