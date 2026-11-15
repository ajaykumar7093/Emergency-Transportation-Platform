import sys
import os

# Add root directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.database import SessionLocal, Base, engine
from app.utils.seed import seed_database
from app.core.logging import logger

def main():
    logger.info("Initializing database schema...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database schema initialized. Running seed data...")
    db = SessionLocal()
    try:
        seed_database(db)
        logger.info("Database initialization and seed complete!")
    finally:
        db.close()

if __name__ == "__main__":
    main()
