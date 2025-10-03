from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import redis

db = SQLAlchemy()
migrate = Migrate()

class RedisClient:
    _client = None
    def init_app(self, app):
        self._client = redis.from_url(app.config['REDIS_URL'])
    @property
    def client(self):
        return self._client

redis_client = RedisClient()