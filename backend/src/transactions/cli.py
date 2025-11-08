import typer
from pathlib import Path

app = typer.Typer()

@app.command()
def process(input: Path = typer.Option(..., help="Path to input CSV file")):
    print(f"Processing: {input}")

if __name__ == "__main__":
    app()
