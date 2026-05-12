import redis
import json
from ..config import settings
from typing import Optional, Any

redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)

def get_cache(key: str) -> Optional[Any]:
    data = redis_client.get(key)
    if data:
        return json.loads(data)
    return None

def set_cache(key: str, value: Any, ttl: int):
    redis_client.setex(key, ttl, json.dumps(value))

def invalidate_post_cache(post_id: int):
    redis_client.delete(f"post:published:{post_id}")

def invalidate_list_cache():
    # Delete all keys matching the list pattern
    keys = redis_client.keys("posts:published:page:*")
    if keys:
        redis_client.delete(*keys)

def get_post_cache_key(post_id: int) -> str:
    return f"post:published:{post_id}"

def get_list_cache_key(page: int, size: int) -> str:
    return f"posts:published:page:{page}:size:{size}"
