import logging
from typing import Any

import asyncpg
from asyncpg import Pool, Connection

from data import config

# Logger sozlash
logging.basicConfig(
    level=logging.INFO,
    handlers=[
        logging.FileHandler("db.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class Database:
    def __init__(self):
        self.pool: Pool|None = None

    async def create_pool(self):
        self.pool = await asyncpg.create_pool(
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            host=config.DB_HOST,
            database=config.DB_NAME,
            port=config.DB_PORT,
        )

    async def execute(self,
                      query: str,
                      *params,
                      fetch: bool = False,
                      fetchval: bool = False,
                      fetchrow: bool = False,
                      execute: bool = False
                      ) -> Any:

        # Log yozish
        logger.info(f"SQL: {query} | Params: {params}")
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                result = None
                if fetch:
                    result = await conn.fetch(query, *params)
                    result = list(map(lambda value: dict(value), result))
                elif fetchval:
                    result = await conn.fetchval(query, *params)
                elif fetchrow:
                    result = await conn.fetchrow(query, *params)
                    result = dict(result) if result else None
                elif execute:
                    result = await conn.execute(query, *params)
                return result

    async def close(self):
        if self.pool:
            await self.pool.close()

    async def create_table_users(self):
        query = """
        CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        tg_id VARCHAR(20) NOT NULL UNIQUE,
        tg_fullname VARCHAR(100) NOT NULL,
        fullname VARCHAR(100) NOT NULL,
        tg_username VARCHAR(100) NULL,
        phone_number VARCHAR(20) NULL
        );
        """
        await self.execute(query, execute=True)

    @classmethod
    async def format_args(cls, query: str, **params):
        # Har bir field uchun $1, $2, $3 ... qo‘yiladi
        placeholders = [f"{key} = ${i + 1}" for i, key in enumerate(params.keys())]
        query += " AND ".join(placeholders)
        return query, tuple(params.values())

    async def add_user(self, tg_id: str, tg_fullname: str, fullname: str, tg_username: str|None=None, phone_number:  str|None=None):
        query = """
        INSERT INTO users (tg_id, tg_fullname, fullname, tg_username, phone_number)
        VALUES ($1, $2, $3, $4, $5)
        returning *
        """
        await self.execute(query, tg_id, tg_fullname, fullname, tg_username, phone_number, fetchrow=True)

    async def select_users(self):
        query = """
        SELECT id, tg_id, tg_fullname, fullname, tg_username, phone_number FROM users
        """
        rows = await self.execute(query, fetch=True)
        # rows bu list[Record]
        return rows

    async def select_user(self, **kwargs):
        query = """
        SELECT id, tg_id, tg_fullname, fullname, tg_username, phone_number FROM users WHERE
        """
        query, values = await self.format_args(query, **kwargs)
        return await self.execute(query, *values, fetchrow=True)

    async def count_users(self):
        query = """
        SELECT COUNT(*) AS count FROM users
        """
        return await self.execute(query, fetchval=True)

    async def update_user_fullname(self, tg_id: int, newfullname: str):
        query = """
        UPDATE users SET fullname = $1 WHERE tg_id = $2
        """
        await self.execute(query, newfullname, tg_id)

    async def delete_user_by_id(self, tg_id: int):
        query = """
        DELETE FROM users WHERE tg_id = $1
        """
        await self.execute(query, tg_id, execute=True)

    async def delete_users(self):
        query = """
        DELETE FROM users WHERE TRUE
        """
        await self.execute(query, execute=True)

    async def truncate_users(self):
        query = """
        TRUNCATE users
        """
        await self.execute(query, execute=True)

    async def drop_table_users(self):
        query = """
        DROP TABLE IF EXISTS users
        """
        await self.execute(query, execute=True)

db = Database()