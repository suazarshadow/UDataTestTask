import logging
from itemadapter import ItemAdapter

from app.db.engine import SQLiteEngine
from app.db.repository import VehicleRepository
from app.constants import DEFAULT_DB_PATH

logger = logging.getLogger(__name__)


class SQLiteStorePipeline:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.engine = None
        self.repository = None

    @classmethod
    def from_crawler(cls, crawler):
        db_path = crawler.settings.get("SQLITE_DB_PATH", DEFAULT_DB_PATH)
        return cls(db_path=db_path)

    def open_spider(self, spider):
        self.engine = SQLiteEngine(self.db_path)
        self.engine.connect()
        self.repository = VehicleRepository(self.engine.session)

    def close_spider(self, spider):
        if self.engine:
            self.engine.close()

    def process_item(self, item, spider):
        data = ItemAdapter(item).asdict()
        self.repository.insert_vehicle(data)
        return item