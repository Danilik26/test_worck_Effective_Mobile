import os

from contextlib import contextmanager, asynccontextmanager
import redis as sync_Redis
import redis.asyncio as async_Redis
from typing import Optional, Generator, AsyncGenerator


class RedisSyncClient:
    def __init__(self, pool: sync_Redis.ConnectionPool):
        self.client = sync_Redis.Redis(connection_pool = pool, decode_responses = True)

    def set_access_session(self, user_id: int, token: str, exp: int):
        self.client.set(f"auth:access:{user_id}", token, ex = exp)

    def set_refresh_session(self, user_id: int, token: str, exp: int):
        self.client.set(f"auth:refresh:{user_id}", token, ex = exp)

    def get_session(self, user_id: int):
        return self.client.get(f"auth:access:{user_id}")
    
    def delete_session(self, user_id):
        self.client.delete(f"auth:access:{user_id}", f"auth:refresh:{user_id}")
    
    def close(self):
        self.client.close()

    
class RedisAsyncClient:
    def __init__(self, pool: async_Redis.ConnectionPool):
        self.client = async_Redis.Redis(connection_pool = pool, decode_responses = True)

    async def set_session(self, user_id: int, token: str, exp: int):
        await self.client.set(f"auth:access:{user_id}", token, ex = exp)

    async def get_session(self, user_id: int):
        return await self.client.get(f"auth:access:{user_id}")
    
    async def delete_session(self, user_id):
        await self.client.delete(f"auth:access:{user_id}", f"auth:refresh:{user_id}")

    async def close(self):
        await self.client.close()


class RedisManager:
    def __init__(self):
        self._sync_pool: sync_Redis.ConnectionPool | None = None
        self._async_pool: async_Redis.ConnectionPool | None = None

    def conf_sync_redis_client(self, host: str, port: int, db: int):
        self._sync_pool = sync_Redis.ConnectionPool(host=host, port=port, db=db)
        return self
    
    def conf_async_redis_client(self, host: str, port: int, db: int):
        self._async_pool = async_Redis.ConnectionPool(host=host, port=port, db=db)
        return self

    @contextmanager
    def sync_conn(self) -> Generator[RedisSyncClient, None, None]:
        if not self._sync_pool:
            raise RuntimeError("Sync Redis pool is not configured")
        
        client = RedisSyncClient(self._sync_pool)
        try:
            yield client
        finally:
            client.close()
    
    @asynccontextmanager
    async def async_conn(self) -> AsyncGenerator[RedisAsyncClient, None]:
        if not self._async_pool:
            raise RuntimeError("Async Redis pool is not configured")
        client = RedisAsyncClient(self._async_pool)
        try:
            yield client
        finally:
            await client.close()
    
redis_manager = RedisManager()