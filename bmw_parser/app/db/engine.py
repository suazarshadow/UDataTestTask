import logging
import sqlite3
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class SQLiteEngine:
    def __init__(self, database: str):
        self.database = Path(database)
        self.session: Optional[sqlite3.Connection] = None

    def connect(self) -> None:
        try:
            db_exists = self.database.exists()
            self.session = sqlite3.connect(str(self.database), check_same_thread=False)
            self.session.row_factory = sqlite3.Row

            if not db_exists:
                logger.info("Database not found. Creating: %s", self.database)

            self.create_schema()
            logger.info("Connected to DB: %s", self.database)
        except sqlite3.Error as e:
            logger.exception("Database connection failed")
            raise RuntimeError("Database connection failed") from e

    def create_schema(self) -> None:
        if not self.session:
            raise RuntimeError("DB session is not initialized")

        cursor = self.session.cursor()
        try:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS vehicle_specs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    model TEXT,
                    mileage INTEGER,
                    registered TEXT,
                    engine INTEGER,
                    range INTEGER,
                    exterior TEXT,
                    fuel TEXT,
                    transmission TEXT,
                    registration TEXT UNIQUE,
                    upholstery TEXT
                )
                """
            )
            cursor.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_vehicle_registration
                ON vehicle_specs (registration)
                """
            )
            self.session.commit()
        finally:
            cursor.close()

    def close(self) -> None:
        if self.session:
            self.session.close()
            self.session = None
            logger.info("Database connection closed")