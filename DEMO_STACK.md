# Společný launcher pro dema

Soubor [run_demo_stack.py](run_demo_stack.py) spustí jedním příkazem:

- FastAPI backend,
- NiceGUI demo,
- Streamlit demo.

## Instalace

Z kořene projektu nainstaluj potřebné balíčky:

- `pip install -r demo_requirements.txt`

## Základní spuštění

- `python run_demo_stack.py`

Po spuštění budou dostupné typicky tyto adresy:

- FastAPI: `http://127.0.0.1:8000`
- NiceGUI: `http://127.0.0.1:8081`
- Streamlit: `http://127.0.0.1:8501`

## Volitelné přepínače

- `python run_demo_stack.py --load-test-data` – nejdřív načte testovací data
- `python run_demo_stack.py --skip-nicegui` – spustí jen FastAPI a Streamlit
- `python run_demo_stack.py --skip-streamlit` – spustí jen FastAPI a NiceGUI
- `python run_demo_stack.py --api-port 9000` – změní port API
- `python run_demo_stack.py --nicegui-port 8090` – změní port NiceGUI
- `python run_demo_stack.py --streamlit-port 8502` – změní port Streamlit

## Ukončení

Pro ukončení všech služeb stačí v terminálu stisknout `Ctrl+C`.
