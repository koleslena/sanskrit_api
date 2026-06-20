from typing import Dict

from dict import DictService

# --- КОНСТАНТЫ И НАСТРОЙКИ ---
AMARA = "amara"
MAX_SUGGESTIONS = 10
DICTS_BASE_DIR = "./dicts/"  
KEYS_FILE = "keys"
DICT_FILE = ".sqlite"
AMARA_DB = "amara.db"
SHABDA_DB = "shabda.db"
SHABDA_TABLE = "shabda"
MW = "mw"

def path_to_suggestions(dict_name: str) -> tuple[str, str]:
    if dict_name.lower() == MW:
        path = f"{DICTS_BASE_DIR}{dict_name}{KEYS_FILE}{DICT_FILE}"
        db_name = f"{dict_name}{KEYS_FILE}"
        return path, db_name
    
    path = f"{DICTS_BASE_DIR}{dict_name}{DICT_FILE}"
    return path, dict_name

def path_to_search(dict_name: str) -> tuple[str, str]:
    path = f"{DICTS_BASE_DIR}{dict_name}{DICT_FILE}"
    return path, dict_name

def path_to_amara_db() -> str:
    return f"{DICTS_BASE_DIR}{AMARA_DB}"

def path_to_shabda() -> tuple[str, str]:
    return f"{DICTS_BASE_DIR}{SHABDA_DB}", SHABDA_TABLE

class DictSet:
    def __init__(self, suggestions: DictService, search: DictService):
        self.dict_suggestions = suggestions
        self.dict_search = search

class DictsManager:
    """Менеджер кэширования подключений к базам данных (Аналог service.Dicts в Go)"""
    def __init__(self):
        self.dict_map: Dict[str, DictSet] = {}

    async def get_dict(self, dict_name: str) -> DictSet:
        dict_name = dict_name.strip().lower()
        if dict_name in self.dict_map:
            return self.dict_map[dict_name]

        if dict_name == AMARA:
            path = path_to_amara_db()
            amara_service = DictService(dict_name, path, amara=True)
            dict_set = DictSet(amara_service, amara_service)
        else:
            # Получаем точные пути и названия таблиц 
            sug_path, sug_db_name = path_to_suggestions(dict_name)
            search_path, search_db_name = path_to_search(dict_name)
            
            # Создаем сервисы. Для 'mw' это будут разные файлы (mwkeys.sqlite и mw.sqlite).
            # Для остальных словарей пути совпадут
            dict_set = DictSet(
                suggestions=DictService(sug_db_name, sug_path),
                search=DictService(search_db_name, search_path)
            )

        self.dict_map[dict_name] = dict_set
        return dict_set

    async def close_all(self):
        for dict_set in self.dict_map.values():
            await dict_set.dict_suggestions.close()
            # Если это не Amara (где они ссылаются на один объект), закрываем второй сервис
            if dict_set.dict_search != dict_set.dict_suggestions:
                await dict_set.dict_search.close()
        self.dict_map.clear()

    