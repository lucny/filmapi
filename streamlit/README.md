# Streamlit ukázka pro Film API

Jednoduché demo nad existujícím FastAPI backendem pro práci s filmy.

## Funkce

- načtení filmů, žánrů a hodnocení z API,
- vytvoření filmu,
- úprava filmu,
- smazání filmu,
- přehled v interaktivní tabulce,
- graf top filmů podle průměrného hodnocení.

## Soubory

- [streamlit/main.py](streamlit/main.py) – Streamlit aplikace
- [streamlit/requirements.txt](streamlit/requirements.txt) – závislosti

## Společné spuštění s backendem a NiceGUI

Pokud chceš spustit celé demo jedním příkazem, použij [run_demo_stack.py](run_demo_stack.py).

1. Nainstaluj společné balíčky:
   - `pip install -r demo_requirements.txt`
2. Spusť celý stack:
   - `python run_demo_stack.py`

Podrobnosti jsou v [DEMO_STACK.md](DEMO_STACK.md).

## Spuštění

1. Spusť FastAPI backend z kořene projektu:
   - `uvicorn app.main:app --reload`
2. Volitelně naplň databázi testovacími daty:
   - `python load_test_data.py`
3. Nainstaluj závislosti:
   - `pip install -r streamlit/requirements.txt`
4. Spusť Streamlit demo:
   - `streamlit run streamlit/main.py`

Aplikace bude typicky dostupná na adrese:

- `http://localhost:8501`

## Konfigurace

Pokud API běží jinde než na `http://127.0.0.1:8000`, nastav proměnnou prostředí `FILM_API_URL`.

Příklad pro PowerShell:

- `$env:FILM_API_URL = "http://127.0.0.1:9000"`
