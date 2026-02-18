import redis
import json
import os

REDIS_HOST = os.getenv("REDIS_HOST", "redis")

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=6379,
    decode_responses=True
)


def set_cache(key: str, value, expire: int = 60):
    redis_client.setex(key, expire, json.dumps(value))


def get_cache(key: str):
    data = redis_client.get(key)
    if data:
        return json.loads(data)
    return None


def delete_cache(key: str):
    redis_client.delete(key)
