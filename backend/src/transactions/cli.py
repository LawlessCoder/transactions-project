import typer
import pandas as pd
from pathlib import Path
from database import Transaction, get_session, engine

app = typer.Typer()

def _process_csv(df: pd.DataFrame):
    df.to_sql(name=Transaction.__tablename__, con=engine, if_exists="append", index=False, method="multi")
        # print(row["category"])

        # transaction = Transaction(date=row["date"], category=row["category"], amount=row["amount"])
        # session.add(transaction)
    # session.commit()

@app.command()
def process(input: Path = typer.Option(..., help="Path to input CSV file")):
    df = pd.read_csv(input)

    _process_csv(df)
    
if __name__ == "__main__":
    app()

