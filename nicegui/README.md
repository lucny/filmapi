# NiceGUI ukázka pro Film API

Jednoduchý klient v NiceGUI nad existujícím FastAPI projektem.

## Co ukázka umí

- načíst seznam filmů z Film API,
- vytvořit nový film,
- upravit existující film,
- smazat vybraný film,
- zobrazit filmy v interaktivním data gridu,
- vykreslit graf top filmů podle průměrného hodnocení.

## Soubory

- [nicegui/main.py](nicegui/main.py) – samotná NiceGUI aplikace
- [nicegui/requirements.txt](nicegui/requirements.txt) – potřebné balíčky pro klienta

## Společné spuštění s backendem a Streamlitem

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
3. Nainstaluj balíčky pro NiceGUI klienta:
   - `pip install -r nicegui/requirements.txt`
4. Spusť NiceGUI ukázku:
   - `python nicegui/main.py`
5. Otevři prohlížeč na adrese:
   - `http://127.0.0.1:8081`

## Konfigurace

Pokud FastAPI neběží na výchozí adrese `http://127.0.0.1:8000`, nastav proměnnou prostředí `FILM_API_URL`.

Příklad:

- PowerShell: `$env:FILM_API_URL = "http://127.0.0.1:9000"`

Ukázka je záměrně jednoduchá a soustředí se na CRUD nad filmy a základní přehled dat.
