from typing import List, Optional
from contextlib import asynccontextmanager
from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import HTMLResponse

from dicts import DictsManager, path_to_shabda
from schemas import KeyData, ShabdaData, Title
from shabda import ShabdaService
from transliteration import TransliterationService

# --- КОНСТАНТЫ И НАСТРОЙКИ ---
MAX_SUGGESTIONS = 10

# --- ИНИЦИАЛИЗАЦИЯ FASTAPI И СЛУЖЕБНЫХ КЛАССОВ ---
dicts_manager = DictsManager()

shabda_path, shabda_table_name = path_to_shabda()
shabda_service = ShabdaService(shabda_path, shabda_table_name)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Код при старте сервера
    yield
    # Код при остановке сервера (закрытие коннектов)
    await dicts_manager.close_all()
    await shabda_service.close()

app = FastAPI(lifespan=lifespan)


# --- ЭНДПОИНТЫ (МАРШРУТЫ) ---
@app.get("/", response_class=HTMLResponse)
async def index_handler():
    try:
        with open("./ui/index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Index file not found")


@app.get("/transliterate")
async def transliterate_handler(term: str = Query(""), output: str = Query("")):
    if term and output:
        ts = TransliterationService("slp1", output)
        return ts.transliterate(term)
    return term


@app.get("/suggest", response_model=List[Title])
async def suggest_handler(dict: str = "mw", term: str = Query(""), input: str = "slp1"):
    if not term:
        return []

    try:
        dict_set = await dicts_manager.get_dict(dict)
    except Exception:
        return []

    # Если входная кодировка не SLP1, переводим терм в SLP1 для поиска по базе
    if input and input.lower() != "slp1":
        term = TransliterationService(input, "slp1").transliterate(term)

    suggestions = await dict_set.dict_suggestions.get_suggestions(term, MAX_SUGGESTIONS)
    
    result = []
    if input and input.lower() != "slp1":
        ts_output = TransliterationService("slp1", input)
        for x in suggestions:
            result.append(Title(name=ts_output.transliterate(x['key']), value=x['key']))
    else:
        for x in suggestions:
            result.append(Title(name=x['key'], value=x['key']))
            
    return result


@app.get("/search", response_model=List[KeyData])
async def search_handler(dict: str = "mw", term: str = Query("")):
    try:
        dict_set = await dicts_manager.get_dict(dict)
    except Exception:
        return []
    
    if term:
        result = await dict_set.dict_search.get_search_result(term)
        return [KeyData(**r) for r in result]
    
    return []


@app.get("/shabda", response_model=List[ShabdaData])
async def shabda_handler(term: str = Query(""), linga: Optional[str] = Query(None)):
    if term:
        result = await shabda_service.get_result(term, linga)
        return [ShabdaData(**r) for r in result]
    return []


@app.get("/shabda/suggest", response_model=List[ShabdaData])
async def shabda_suggestions_handler(term: str = Query("")):
    if term:
        result = await shabda_service.get_result_suggestions(term)
        return [ShabdaData(**r) for r in result]
    return []


@app.get("/search/list")
async def search_list_handler(dict: str = "mw", term: str = Query("")):
    try:
        dict_set = await dicts_manager.get_dict(dict)
    except Exception:
        return []

    if term:
        result = await dict_set.dict_search.get_result_for_num(term)
        if len(result) == 1:
            lnum = result[0]['lnum']
            # захардкожен шаг в 15 единиц (result[0].Lnum, 15)
            list_items = await dict_set.dict_search.get_result_list(lnum, 15)
            return list_items
            
    return []