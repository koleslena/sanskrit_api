from pydantic import BaseModel

# --- PYDANTIC МОДЕЛИ (СХЕМЫ) ---
class KeyData(BaseModel):
    key: str
    lnum: float
    data: str

class Title(BaseModel):
    name: str
    value: str

class ShabdaData(BaseModel):
    word: str
    forms: str
    linga: str
