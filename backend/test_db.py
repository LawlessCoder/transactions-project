from transactions.database import Transaction, init_db, get_session

def main():
    init_db()
    session = get_session()
    session.add(Transaction(date="2025-11-08", category="Food", amount=50.0))
    session.commit()

    results = session.query(Transaction).all()
    for t in results:
        print(f"ID: {t.id}, Date: {t.date}, Category: {t.category}, Amount: {t.amount}")

if __name__ == "__main__":
    main()
