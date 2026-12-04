# 09: Usunięcie warstwy AI

**Co dostarcza:** repo przestaje być generatorem CV przez klucz API i staje się serwerem danych dla agenta. Znikają `ai_handler`, endpointy `/generate_*`, `/save_api_key`, `/get_api_key_status`, `/api_guide/*`, ekrany i instrukcje klucza, pliki `resume_*.json` oraz zależności `langchain*`. PDF, podgląd i historia aplikacji działają dalej — sprawdzone uruchomieniem, nie importem.

**Blocked by:** 06

**Status:** ready-for-agent

- [ ] endpointy `/generate_*`, `/save_cover_letter`, `/load_cover_letter`, `/save_api_key`, `/get_api_key_status`, `/api_guide/*` nie istnieją i żaden szablon ich nie woła
- [ ] usunięte: obsługa AI, `ai_config.json.example`, `API_KEY_INSTRUCTIONS.md`, `resume_*.json`, `resume.md`, `cover_letter_*.json`, szablony instrukcji klucza
- [ ] `requirements.txt` bez `langchain*`; `pydantic` zostaje tylko jeśli faktycznie używany
- [ ] `grep -ri` po „openai”, „langchain”, „api_key”, „gemini” w repo zwraca pusto (poza historią gita)
- [ ] po usunięciu nadal działa: podgląd kompozycji, pobranie PDF, lista aplikacji
