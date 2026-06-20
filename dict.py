from typing import List, Optional
import aiosqlite

from utils import clean_data

AMARA_SELECT_START = (
    "SELECT w_word as key, w_id as lnum, "
    "w_artha || '*' || w_synonyms || '*' || sh.sh_text_line1 || '**' || "
    "sh.sh_text_line2 || '***' || sh.sh_number as data "
    "FROM words m JOIN shlokas sh ON m.w_shloka_id = sh.sh_id "
)

AMARA_SELECT_SUGGEST_START = (
    "SELECT w_word as key, w_id as lnum, '' as data "
    "FROM words m JOIN shlokas sh ON m.w_shloka_id = sh.sh_id "
)

class DictService:
    def __init__(self, db_name: str, db_path: str, amara=False):
        self.db_name = db_name
        self.db_path = db_path
        self.amara = amara
        self._conn: Optional[aiosqlite.Connection] = None

    async def get_conn(self) -> aiosqlite.Connection:
        if self._conn is None:
            self._conn = await aiosqlite.connect(self.db_path)
            # Включаем чувствительность к регистру для LIKE
            await self._conn.execute("PRAGMA case_sensitive_like = true")
            self._conn.row_factory = aiosqlite.Row
        return self._conn

    async def close(self):
        if self._conn:
            await self._conn.close()
            self._conn = None

    def _get_query(self, dict_query: str, amara_query: str) -> str:
        return amara_query if self.amara else dict_query

    async def _load_data(self, query: str, params: tuple = ()) -> List[dict]:
        conn = await self.get_conn()
        async with conn.execute(query, params) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def _load_string(self, query: str, params: tuple = ()) -> List[str]:
        conn = await self.get_conn()
        async with conn.execute(query, params) as cursor:
            rows = await cursor.fetchall()
            return [row[0] for row in rows]

    async def get_suggestions(self, term: str, limit: int) -> List[dict]:
        dict_query = f"SELECT * FROM {self.db_name} m WHERE m.key LIKE ? ORDER BY lnum LIMIT ?"
        amara_query = AMARA_SELECT_SUGGEST_START + " WHERE m.w_word LIKE ? ORDER BY w_id LIMIT ?"
        return await self._load_data(self._get_query(dict_query, amara_query), (f"{term}%", limit))

    async def get_suggestion(self, term: str) -> List[dict]:
        dict_query = f"SELECT * FROM {self.db_name} m WHERE m.key LIKE ? ORDER BY lnum LIMIT 1"
        amara_query = AMARA_SELECT_START + " WHERE m.w_word LIKE ? ORDER BY w_id LIMIT 1"
        return await self._load_data(self._get_query(dict_query, amara_query), (term,))

    async def get_search_result(self, term: str) -> List[dict]:
        dict_query = f"SELECT * FROM {self.db_name} m WHERE m.key LIKE ? ORDER BY lnum"
        amara_query = AMARA_SELECT_START + " WHERE m.w_word LIKE ? ORDER BY w_id"
        return await self._load_data(self._get_query(dict_query, amara_query), (term,))

    async def get_result(self, nums: str) -> List[dict]:
        # 1. Получаем развернутую строку диапазонов (например, "79144,117.11,117.12")
        cleaned_data_str = clean_data(nums)
        
        # 2. Превращаем строку в список реальных чисел (int или float)
        cleaned_nums = []
        for n in cleaned_data_str.split(","):
            n = n.strip()
            if n:
                try:
                    # Если есть точка — это float (REAL), если нет — int (INTEGER)
                    if "." in n:
                        cleaned_nums.append(float(n))
                    else:
                        cleaned_nums.append(int(n))
                except ValueError:
                    continue  # Пропускаем, если строка не конвертируется в число

        if not cleaned_nums:
            return []
            
        placeholders = ",".join(["?"] * len(cleaned_nums))
        
        dict_query = f"SELECT * FROM {self.db_name} m WHERE m.lnum IN ({placeholders})"
        amara_query = AMARA_SELECT_START + f" WHERE m.w_id IN ({placeholders})"
        return await self._load_data(self._get_query(dict_query, amara_query), tuple(cleaned_nums))

    async def get_result_for_num(self, term: str) -> List[dict]:
        dict_query = f"SELECT * FROM {self.db_name} m WHERE m.key LIKE ? ORDER BY lnum LIMIT 1"
        amara_query = AMARA_SELECT_START + " WHERE m.w_word LIKE ? ORDER BY w_id LIMIT 1"
        return await self._load_data(self._get_query(dict_query, amara_query), (term,))

    async def get_result_list(self, lnum: float, count: float) -> List[str]:
        dict_query = f"SELECT m.key FROM {self.db_name} m WHERE m.lnum >= ? AND m.lnum <= ? GROUP BY m.key ORDER BY m.lnum"
        amara_query = "SELECT w_word as key FROM words m WHERE m.w_id >= ? AND m.w_id <= ? GROUP BY m.w_word ORDER BY m.w_id"
        return await self._load_string(self._get_query(dict_query, amara_query), (lnum - count, lnum + count))
