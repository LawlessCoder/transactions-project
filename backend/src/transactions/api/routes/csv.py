from typing import List, Dict
from io import TextIOWrapper
from fastapi import BackgroundTasks, APIRouter
from fastapi import UploadFile, File
from fastapi.responses import JSONResponse
from transactions.schemas import TransactionSchema
import uuid

router = APIRouter(prefix="/csvs", tags=["CSVs"])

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

@router.post("/upload-csv")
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
