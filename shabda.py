from typing import List, Optional
import aiosqlite
from dicts import SHABDA_TABLE

class ShabdaService:
    def __init__(self, db_path: str, table_name: str = SHABDA_TABLE):
        self.db_path = db_path
        self.table_name = table_name
        self._conn: Optional[aiosqlite.Connection] = None

    async def get_conn(self) -> aiosqlite.Connection:
        if self._conn is None:
            self._conn = await aiosqlite.connect(self.db_path)
            await self._conn.execute("PRAGMA case_sensitive_like = true")
            self._conn.row_factory = aiosqlite.Row
        return self._conn

    async def close(self):
        if self._conn:
            await self._conn.close()
            self._conn = None

    async def get_result(self, term: str, linga: Optional[str] = None) -> List[dict]:
        conn = await self.get_conn()
        if linga:
            query = f"SELECT s.sha_word as word, s.sha_linga as linga, s.sha_forms as forms FROM {self.table_name} s WHERE s.sha_word LIKE ? AND s.sha_linga = ? ORDER BY sha_id LIMIT 1"
            async with conn.execute(query, (term, linga.upper())) as cursor:
                return [dict(r) for r in await cursor.fetchall()]
        else:
            query = f"SELECT s.sha_word as word, s.sha_linga as linga, s.sha_forms as forms FROM {self.table_name} s WHERE s.sha_word LIKE ? ORDER BY sha_id"
            async with conn.execute(query, (term,)) as cursor:
                return [dict(r) for r in await cursor.fetchall()]

    async def get_result_suggestions(self, term: str) -> List[dict]:
        conn = await self.get_conn()
        query = f"SELECT s.sha_word as word, s.sha_linga as linga, '' as forms FROM {self.table_name} s WHERE s.sha_word LIKE ? ORDER BY sha_id"
        async with conn.execute(query, (f"{term}%",)) as cursor:
            return [dict(r) for r in await cursor.fetchall()]
