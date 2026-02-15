import os

from redis import Redis as sync_Redis
from redis.asyncio import Redis as async_Redis
from typing import Optional


class RedisSyncClient:
    def __init__(self, **kwargs):
        self.client = sync_Redis(**kwargs, decode_responses = True)

    def set_session(self, user_id: int, token: str, exp: int):
        self.client.set(f"auth:access:{user_id}", token, ex = exp)

    def get_session(self, user_id: int):
        return self.client.get(f"auth:access:{user_id}")
    
    def delete_session(self, user_id):
        self.client.delete(f"auth:access:{user_id}", f"auth:refresh:{user_id}")

    
class RedisAsyncClient:
    def __init__(self, **kwargs):
        self.client = async_Redis(**kwargs, decode_responses = True)

    async def set_session(self, user_id: int, token: str, exp: int):
        await self.client.set(f"auth:access:{user_id}", token, ex = exp)

    async def get_session(self, user_id: int):
        return await self.client.get(f"auth:access:{user_id}")
    
    async def delete_session(self, user_id):
        await self.client.delete(f"auth:access:{user_id}", f"auth:refresh:{user_id}")


class RedisManager:
    def __init__(self):
        self._config = {
            "host": os.getenv("REDIS_HOST"),
            "port":os.getenv("REDIS_PORT"),
        }
        self._sync_instance = None
        self._async_instance = None

    def conf_sync_redis_client(self, host: str, port: int, db: int):
        self._sync_instance = RedisSyncClient(host=host, port=port, db=db)
    
    def conf_sync_redis_client(self, host: str, port: int, db: int):
        self._async_instance = RedisAsyncClient(host=host, port=port, db=db)

    @property
    def sync_conn(self) -> RedisSyncClient:
        if not self._sync_instance:
            raise Exception("Sync redis not configured!")
        return self._sync_instance
    
    @property
    def async_conn(self) -> RedisAsyncClient:
        if not self._async_instance:
            raise Exception("Async redis not configured!")
        return self._async_instance