# 09: Usunięcie warstwy AI

**Co dostarcza:** repo przestaje być generatorem CV przez klucz API i staje się serwerem danych dla agenta. Znikają `ai_handler`, endpointy `/generate_*`, `/save_api_key`, `/get_api_key_status`, `/api_guide/*`, ekrany i instrukcje klucza, pliki `resume_*.json` oraz zależności `langchain*`. PDF, podgląd i historia aplikacji działają dalej — sprawdzone uruchomieniem, nie importem.

**Blocked by:** 06

**Status:** resolved

- [x] endpointy `/generate_*`, `/save_cover_letter`, `/load_cover_letter`, `/save_api_key`, `/get_api_key_status`, `/api_guide/*` nie istnieją i żaden szablon ich nie woła
- [x] usunięte: obsługa AI, `ai_config.json.example`, `API_KEY_INSTRUCTIONS.md`, `resume_*.json`, `resume.md`, `cover_letter_*.json`, szablony instrukcji klucza
- [x] `requirements.txt` bez `langchain`, `langchain-core`, `langchain-google-genai`, `langchain-openai`, `langchain-community` i `pydantic` — wszystkie sześć mają jedynego konsumenta w `static/python/ai_handler.py`
- [x] po usunięciu `grep -rn "langchain\|pydantic" --include="*.py" .` zwraca pusto; `flask`, `playwright`, `Werkzeug` i `mcp` zostają
- [x] `grep -ri` po „openai”, „langchain”, „api_key”, „gemini” w repo zwraca pusto (poza historią gita)
- [x] po usunięciu nadal działa: podgląd kompozycji, pobranie PDF, lista aplikacji

## Comments

- Zależności do wycięcia ustalone `grep`-em po repo: `langchain`, `langchain-core`, `langchain-google-genai`, `langchain-openai`, `langchain-community`, `pydantic`. `Werkzeug` zostaje (`secure_filename` w uploadzie zdjęcia), `playwright` zostaje (render PDF).
- Zrobione: `app.py` przepisany na powierzchnię konsoli (Spa, profil, kwalifikacje, role, zdjęcie, podgląd, PDF, `/api/health`); usunięte `static/python/`, `static/prompts/`, `static/docs/`, `static/scripts/`, `static/style/`, `templates/`, `static/scripts/resume*.json`, `cover_letter*.json`, `ai_config.json.example` oraz historyczne zadania `.github/tasks/` opisujące starą warstwę (zostaje `AGENT_MCP_REDESIGN.md`). `requirements.txt`: `flask`, `playwright`, `Werkzeug`, `mcp`, `pytest`.
- `README.md` przepisany na obecny kształt (serwer danych dla agenta, dwa wejścia obrazu); standardy backendu przestały dopuszczać bibliotekę modeli, bo nie jest już zależnością.
- Nowy test `tests/test_legacy_removed.py` pilnuje, że żadna trasa legacy nie wróci, `requirements.txt` nie zawiera wyciętych pakietów, a moduły Pythona nie wspominają dostawcy generowania.
- Weryfikacja: `pytest` 102 zielone, `vite build` przechodzi. Podgląd i PDF sprawdzone w kontenerze użytkownika (wcześniejsze commity).
