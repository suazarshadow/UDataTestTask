import logging
import sqlite3

logger = logging.getLogger(__name__)


class VehicleRepository:
    def __init__(self, connection: sqlite3.Connection):
        self.connection = connection

    def exists_by_registration(self, registration: str) -> bool:
        if not registration:
            return False

        cursor = self.connection.cursor()
        try:
            cursor.execute(
                "SELECT 1 FROM vehicle_specs WHERE registration = ? LIMIT 1",
                (registration,),
            )
            return cursor.fetchone() is not None
        finally:
            cursor.close()

    def insert_vehicle(self, data: dict) -> bool:
        registration = data.get("registration")

        if registration and self.exists_by_registration(registration):
            logger.info("Duplicate skipped: registration=%s", registration)
            return False

        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        values = tuple(data.values())

        query = f"INSERT INTO vehicle_specs ({columns}) VALUES ({placeholders})"

        cursor = self.connection.cursor()
        try:
            cursor.execute(query, values)
            self.connection.commit()
            logger.info("Inserted vehicle: registration=%s", registration)
            return True
        except sqlite3.IntegrityError:
            logger.warning("Unique constraint hit: registration=%s", registration)
            self.connection.rollback()
            return False
        except sqlite3.Error as e:
            self.connection.rollback()
            logger.exception("Insert failed")
            raise RuntimeError(f"Insert failed: {e}") from e
        finally:
            cursor.close()