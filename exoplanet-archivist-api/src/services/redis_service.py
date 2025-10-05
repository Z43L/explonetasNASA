from redis import Redis
import json

class RedisService:
    def __init__(self, host='localhost', port=6379, db=0):
        self.redis_client = Redis(host=host, port=port, db=db)

    def set_cache(self, key, value, expiration=None):
        """Set a value in the Redis cache."""
        if expiration:
            self.redis_client.setex(key, expiration, json.dumps(value))
        else:
            self.redis_client.set(key, json.dumps(value))

    def get_cache(self, key):
        """Retrieve a value from the Redis cache."""
        value = self.redis_client.get(key)
        return json.loads(value) if value else None

    def delete_cache(self, key):
        """Delete a value from the Redis cache."""
        self.redis_client.delete(key)

    def clear_cache(self):
        """Clear all data from the Redis cache."""
        self.redis_client.flushdb()