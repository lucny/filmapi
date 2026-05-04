# Film API

Jednoduchý školní projekt pro správu filmů, uživatelů, žánrů a hodnocení.

Projekt obsahuje:

- REST API ve FastAPI,
- databázové modely v SQLAlchemy,
- testovací data v JSON,
- analytický notebook v Jupyteru,
- demo klienta v NiceGUI,
- demo klienta ve Streamlit,
- společný launcher pro spuštění celého stacku.

## Struktura projektu

- [app/main.py](app/main.py) – endpointy FastAPI
- [app/models.py](app/models.py) – SQLAlchemy modely
- [app/schemas.py](app/schemas.py) – validační schémata
- [app/database.py](app/database.py) – připojení k SQLite
- [load_test_data.py](load_test_data.py) – naplnění databáze testovacími daty
- [test_data.json](test_data.json) – vzorová data
- [jupyter/analysis.ipynb](jupyter/analysis.ipynb) – jednoduchá analýza dat
- [nicegui/main.py](nicegui/main.py) – NiceGUI demo
- [streamlit/main.py](streamlit/main.py) – Streamlit demo
- [run_demo_stack.py](run_demo_stack.py) – společné spuštění FastAPI, NiceGUI a Streamlit

## Instalace

Doporučený postup ve virtuálním prostředí:

1. vytvoř a aktivuj virtuální prostředí,
2. nainstaluj závislosti:
   - `pip install -r requirements.txt`

## Spuštění FastAPI

Z kořene projektu:

- `uvicorn app.main:app --reload`

API poběží typicky na adrese:

- `http://127.0.0.1:8000`

## Naplnění databáze testovacími daty

- `python load_test_data.py`

Databáze SQLite je uložena v souboru:

- [films.db](films.db)

## Demo klienti

### NiceGUI

- dokumentace: [nicegui/README.md](nicegui/README.md)
- spuštění: `python nicegui/main.py`

### Streamlit

- dokumentace: [streamlit/README.md](streamlit/README.md)
- spuštění: `streamlit run streamlit/main.py`

## Spuštění celého stacku jedním příkazem

- `python run_demo_stack.py`

Podrobnosti jsou v [DEMO_STACK.md](DEMO_STACK.md).

## VS Code úlohy

Projekt obsahuje i úlohy v [.vscode/tasks.json](.vscode/tasks.json) pro spuštění:

- celého stacku,
- samotného FastAPI,
- NiceGUI,
- Streamlit.

Ve VS Code použij `Terminal > Run Task`.

## Použité technologie

- FastAPI
- SQLAlchemy
- Pydantic
- Uvicorn
- NiceGUI
- Streamlit
- Pandas
- Altair
- Matplotlib
- Jupyter
- HTTPX

## Poznámka k databázi

Soubor [films.db](films.db) není v `.gitignore`, takže může zůstat součástí projektu.
