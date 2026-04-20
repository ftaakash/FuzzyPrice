import os
import logging
from motor.motor_asyncio import AsyncIOMotorClient

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self._client = None
        self._db = None
        self._mock_mode = False
        
    def connect(self):
        self._mock_mode = os.environ.get('MOCK_DATABASE', 'false').lower() == 'true'
        if self._mock_mode:
            logger.info("Running in MOCK DATABASE mode")
            return
            
        try:
            mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
            db_name = os.environ.get('DB_NAME', 'fuzzyprice')
            self._client = AsyncIOMotorClient(mongo_url, serverSelectionTimeoutMS=2000)
            self._db = self._client[db_name]
            logger.info(f"Connected to MongoDB: {db_name}")
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            logger.warning("Falling back to MOCK DATABASE mode")
            self._mock_mode = True

    @property
    def db(self):
        return self._db

    @property
    def is_mock(self):
        return self._mock_mode

    def close(self):
        if self._client:
            self._client.close()

db_instance = Database()

def get_db():
    return db_instance.db

def is_mock():
    return db_instance.is_mock
