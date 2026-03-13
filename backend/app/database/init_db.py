from app.database.db import engine, Base
from app.models.transaction import User, Transaction

def init_db():
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    init_db()
    print("Tables created successfully :)")