from indic_transliteration import sanscript

# Маппинг схем транслитерации для библиотеки indic-transliteration
SCHEME_MAP = {
    "slp1": sanscript.SLP1,
    "devanagari": sanscript.DEVANAGARI,
    "iast": sanscript.IAST,
    "hk": sanscript.HK,
    "itrans": sanscript.ITRANS,
}

# --- СЕРВИС ТРАНСЛИТЕРАЦИИ И СЛОВАРЕЙ ---
class TransliterationService:
    def __init__(self, input_scheme: str, output_scheme: str):
        self.src = SCHEME_MAP.get(input_scheme.lower(), sanscript.SLP1)
        self.dst = SCHEME_MAP.get(output_scheme.lower(), sanscript.SLP1)

    def transliterate(self, text: str) -> str:
        if not text:
            return ""
        return sanscript.transliterate(text, self.src, self.dst)