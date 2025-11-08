import typer
import pandas as pd
from pathlib import Path
from transactions.models import Transaction 
from transactions.database import engine, init_db

app = typer.Typer()

@app.command()
def initialize_db():
    init_db()

@app.command()
def import_csv(input: Path = typer.Option(..., help="Path to input CSV file")):
    df = pd.read_csv(input)
    df.columns = df.columns.str.lower().str.strip()
    df.to_sql(name=Transaction.__tablename__, con=engine, if_exists="append", index=False, method="multi")

if __name__ == "__main__":
    app()
