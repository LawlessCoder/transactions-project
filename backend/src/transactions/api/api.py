from fastapi import Request
from fastapi import FastAPI
from transactions.processors import StatementProcessor
from transactions.api.routes import statements, transactions

app = FastAPI()
app.include_router(statements.router)
app.include_router(transactions.router)
processor = StatementProcessor()
    
@app.get("/hello")
async def hello(request: Request):
    return { "message": "Hello, world!" }
