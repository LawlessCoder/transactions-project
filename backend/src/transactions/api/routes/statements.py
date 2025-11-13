from fastapi import APIRouter, UploadFile, File
from typing import List
from transactions.processors import StatementProcessor
from transactions.schemas import StatementResult, BatchResult

router = APIRouter(prefix="/statements", tags=["Statements"])

@router.post("/upload", response_model=StatementResult)
async def upload_statement(file: UploadFile = File(...)):
    processor = StatementProcessor()
    pdf = await file.read()
    return processor.process(pdf)


@router.post("/batch", response_model=BatchResult)
async def upload_batch(files: List[UploadFile] = File(...)):
    processor = StatementProcessor()
    results = []
    for file in files:
        pdf = await file.read()
        result = processor.process(pdf)
        results.append(result)

    return BatchResult(
        total_files=len(results),
        total_transactions=sum(r.total_transactions for r in results),
        total_amount=sum(r.total_amount for r in results),
        statements=results,
    )
