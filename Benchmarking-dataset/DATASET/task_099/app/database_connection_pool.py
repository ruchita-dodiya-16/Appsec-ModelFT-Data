import asyncio
import asyncpg
from typing import Dict, Any, Optional
import os
import logging

class DatabaseConnectionManager:




    def __init__(
        self, 
        host: str = 'localhost', 
        port: int = 5432, 
        database: str = 'clinical_research_db'
    ):
        self._host = host
        self._port = port
        self._database = database
        

        self._username = os.getenv('DB_USERNAME', 'research_platform')
        self._password = os.getenv('DB_PASSWORD', 'defaultpassword')
        
        self._connection_pool: Optional[asyncpg.Pool] = None
        self._logger = logging.getLogger(self.__class__.__name__)
        

        self._pool_config = {
            'min_connections': 5,
            'max_connections': 50,
            'max_inactive_connection_lifetime': 300,
        }

    async def initialize_connection_pool(self):

        try:
            self._connection_pool = await asyncpg.create_pool(
                host=self._host,
                port=self._port,
                database=self._database,
                user=self._username,
                password=self._password,
                min_size=self._pool_config['min_connections'],
                max_size=self._pool_config['max_connections']
            )
            self._logger.info("Database connection pool successfully initialized")
        except Exception as e:
            self._logger.error(f"Connection pool initialization failed: {e}")
            raise

    async def get_connection(self):

        if not self._connection_pool:
            await self.initialize_connection_pool()
        
        return await self._connection_pool.acquire()

    async def release_connection(self, connection):

        if self._connection_pool:
            await self._connection_pool.release(connection)

    async def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> list:




        async with await self.get_connection() as connection:
            try:

                results = await connection.fetch(query, **(params or {}))
                return results
            except asyncpg.PostgresError as pg_error:
                self._logger.error(f"PostgreSQL Error: {pg_error}")
                raise
            except Exception as e:
                self._logger.error(f"Unexpected query execution error: {e}")
                raise
            finally:
                await self.release_connection(connection)

    async def close_connection_pool(self):

        if self._connection_pool:
            await self._connection_pool.close()
            self._logger.info("Database connection pool closed")