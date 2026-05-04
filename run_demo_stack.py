from __future__ import annotations

import argparse
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import httpx

ROOT_DIR = Path(__file__).resolve().parent
DEFAULT_HOST = '127.0.0.1'
DEFAULT_API_PORT = 8000
DEFAULT_NICEGUI_PORT = 8081
DEFAULT_STREAMLIT_PORT = 8501
STARTUP_TIMEOUT = 30.0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description='Spustí FastAPI backend, NiceGUI demo a Streamlit demo jedním příkazem.'
    )
    parser.add_argument('--host', default=DEFAULT_HOST, help='Host pro všechny služby.')
    parser.add_argument('--api-port', type=int, default=DEFAULT_API_PORT, help='Port FastAPI backendu.')
    parser.add_argument('--nicegui-port', type=int, default=DEFAULT_NICEGUI_PORT, help='Port NiceGUI dema.')
    parser.add_argument('--streamlit-port', type=int, default=DEFAULT_STREAMLIT_PORT, help='Port Streamlit dema.')
    parser.add_argument(
        '--load-test-data',
        action='store_true',
        help='Před spuštěním načte testovací data ze souboru test_data.json.',
    )
    parser.add_argument(
        '--skip-nicegui',
        action='store_true',
        help='Nespouštět NiceGUI demo.',
    )
    parser.add_argument(
        '--skip-streamlit',
        action='store_true',
        help='Nespouštět Streamlit demo.',
    )
    return parser


def create_env(api_url: str) -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault('PYTHONUNBUFFERED', '1')
    env['FILM_API_URL'] = api_url
    return env


def run_optional_loader(env: dict[str, str]) -> None:
    print('→ Načítám testovací data...')
    subprocess.run([sys.executable, 'load_test_data.py'], cwd=ROOT_DIR, env=env, check=True)


def start_process(name: str, command: list[str], env: dict[str, str]) -> subprocess.Popen[bytes]:
    print(f"→ Spouštím {name}: {' '.join(command)}")
    return subprocess.Popen(command, cwd=ROOT_DIR, env=env)


def wait_for_api(api_url: str, timeout: float) -> None:
    deadline = time.time() + timeout
    last_error: Exception | None = None
    while time.time() < deadline:
        try:
            response = httpx.get(f'{api_url}/films/', timeout=2.0)
            if response.status_code < 500:
                print(f'✓ FastAPI je připravené na {api_url}')
                return
        except Exception as exc:  # noqa: BLE001
            last_error = exc
        time.sleep(0.5)
    raise RuntimeError(f'FastAPI se nepodařilo spustit do {timeout} s. Poslední chyba: {last_error}')


def terminate_process(name: str, process: subprocess.Popen[bytes]) -> None:
    if process.poll() is not None:
        return

    print(f'→ Ukončuji {name}...')
    process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        print(f'! Vynucené ukončení {name}')
        process.kill()
        process.wait(timeout=5)


def main() -> int:
    args = build_parser().parse_args()

    api_url = f'http://{args.host}:{args.api_port}'
    env = create_env(api_url)
    processes: list[tuple[str, subprocess.Popen[bytes]]] = []

    try:
        if args.load_test_data:
            run_optional_loader(env)

        api_process = start_process(
            'FastAPI backend',
            [
                sys.executable,
                '-m',
                'uvicorn',
                'app.main:app',
                '--host',
                args.host,
                '--port',
                str(args.api_port),
            ],
            env,
        )
        processes.append(('FastAPI backend', api_process))
        wait_for_api(api_url, STARTUP_TIMEOUT)

        if not args.skip_nicegui:
            nicegui_process = start_process(
                'NiceGUI demo',
                [sys.executable, 'nicegui/main.py'],
                {**env, 'NICEGUI_PORT': str(args.nicegui_port)},
            )
            processes.append(('NiceGUI demo', nicegui_process))

        if not args.skip_streamlit:
            streamlit_process = start_process(
                'Streamlit demo',
                [
                    sys.executable,
                    '-m',
                    'streamlit',
                    'run',
                    'streamlit/main.py',
                    '--server.headless=true',
                    '--server.port',
                    str(args.streamlit_port),
                    '--browser.gatherUsageStats=false',
                ],
                env,
            )
            processes.append(('Streamlit demo', streamlit_process))

        print('\nSpuštěné služby:')
        print(f'- FastAPI:    {api_url}')
        if not args.skip_nicegui:
            print(f'- NiceGUI:    http://{args.host}:{args.nicegui_port}')
        if not args.skip_streamlit:
            print(f'- Streamlit:  http://{args.host}:{args.streamlit_port}')
        print('\nPro ukončení stiskni Ctrl+C.')

        while True:
            for name, process in processes:
                exit_code = process.poll()
                if exit_code is not None:
                    raise RuntimeError(f'Služba {name} byla neočekávaně ukončena s kódem {exit_code}.')
            time.sleep(1)
    except KeyboardInterrupt:
        print('\nPřijato Ctrl+C, ukončuji služby...')
        return 0
    finally:
        for name, process in reversed(processes):
            terminate_process(name, process)

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
