from typing import List, Dict
from io import TextIOWrapper
from fastapi import Request, HTTPException
from fastapi import FastAPI, BackgroundTasks
from fastapi import Depends
from fastapi import UploadFile, File
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from transactions.schemas import TransactionSchema
from transactions.models import TransactionModel
from transactions.database import get_db
from transactions.processors import PNCParser
from transactions.processors import StatementProcessor
from transactions.schemas import *
import uuid

app = FastAPI()
processor = StatementProcessor()

TASKS = {}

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
    
    TASKS[task_id] = { "rows_added": added_count, "errors": errors }

@app.get("/hello")
async def hello(request: Request):
    return { "message": "Hello, world!" }

@app.post("/upload_statement", response_model=TransactionSummaryResponse)
async def upload_statement(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    pdf_bytes = await file.read()

    try:
        # Process the PDF and extract transactions
        transactions: List[TransactionSchema] = processor.process(pdf_bytes)
    except ValueError as e:
        # Parser could not identify bank or parse PDF
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        # Unexpected error
        raise HTTPException(status_code=500, detail="Internal processing error")

    # Generate summary info
    total_amount = sum(t.amount for t in transactions)
    response = TransactionSummaryResponse(
        transactions=transactions,
        total_transactions=len(transactions),
        total_amount=total_amount
    )

    return response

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


@app.post("/upload_statements_batch", response_model=TransactionSummaryResponse)
async def upload_statements_batch(files: List[UploadFile] = File(...)):
    all_transactions: List[TransactionSchema] = []
    failed_files = []

    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            failed_files.append(file.filename)
            continue

        pdf_bytes = await file.read()
        try:
            txns = processor.process(pdf_bytes)
            all_transactions.extend(txns)
        except Exception as e:
            # Could log e for debugging
            failed_files.append(file.filename)

    if not all_transactions:
        raise HTTPException(status_code=422, detail=f"Failed to process any files: {failed_files}")

    total_amount = sum(t.amount for t in all_transactions)
    response = TransactionSummaryResponse(
        transactions=all_transactions,
        total_transactions=len(all_transactions),
        total_amount=total_amount
    )

    return response

@app.get("/tasks")
def tasks():
    response = { "tasks": [ { "task_id": task_id, "info": info } for task_id, info in TASKS.items() ] }
    return response

@app.get("/tasks/{task_id}")
def get_task_status(task_id: str):
    result = TASKS.get(task_id)
    if not result:
        return { "error": "Task not found or still processing" }
    return result

@app.get("/transactions", response_model=List[TransactionSchema])
async def read_transactions(db: Session = Depends(get_db)):
    return db.query(TransactionModel).all()
 