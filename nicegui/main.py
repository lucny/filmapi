import asyncio
import os
from collections import defaultdict
from typing import Any

import httpx
from nicegui import ui

API_BASE_URL = os.getenv('FILM_API_URL', 'http://127.0.0.1:8000')
HTTP_TIMEOUT = 10.0
NICEGUI_PORT = int(os.getenv('NICEGUI_PORT', '8081'))


async def api_request(method: str, path: str, json_data: dict[str, Any] | None = None) -> Any:
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=HTTP_TIMEOUT) as client:
        response = await client.request(method, path, json=json_data)
        response.raise_for_status()
        if not response.content:
            return None
        return response.json()


async def fetch_dashboard_data() -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    films, ratings, genres = await asyncio.gather(
        api_request('GET', '/films/'),
        api_request('GET', '/ratings/'),
        api_request('GET', '/genres/'),
    )
    return films or [], ratings or [], genres or []


async def enrich_films(films: list[dict[str, Any]], ratings: list[dict[str, Any]]) -> list[dict[str, Any]]:
    genre_responses = await asyncio.gather(
        *(api_request('GET', f"/films/{film['id']}/genres/") for film in films),
        return_exceptions=True,
    ) if films else []

    ratings_by_film: dict[int, list[float]] = defaultdict(list)
    for rating in ratings:
        film_id = rating.get('film_id')
        score = rating.get('score')
        if isinstance(film_id, int) and isinstance(score, (int, float)):
            ratings_by_film[film_id].append(float(score))

    rows: list[dict[str, Any]] = []
    for film, genre_response in zip(films, genre_responses):
        genre_names: list[str] = []
        if isinstance(genre_response, list):
            genre_names = [genre.get('name', '') for genre in genre_response if isinstance(genre, dict)]

        scores = ratings_by_film.get(film['id'], [])
        average_score = round(sum(scores) / len(scores), 2) if scores else None
        rows.append({
            'id': film['id'],
            'title': film.get('title', ''),
            'year': film.get('year', ''),
            'genres': ', '.join(genre_names),
            'rating_count': len(scores),
            'avg_score': average_score,
        })

    return rows


@ui.page('/')
async def index() -> None:
    selected_film_id: int | None = None

    ui.page_title('NiceGUI + Film API')

    async def refresh_dashboard() -> None:
        try:
            films, ratings, genres = await fetch_dashboard_data()
            rows = await enrich_films(films, ratings)
        except httpx.HTTPError as exc:
            ui.notify(f'Nepodařilo se načíst data z API: {exc}', type='negative')
            return

        grid.options['rowData'] = rows
        grid.update()

        stats_film_count.set_text(str(len(films)))
        stats_genre_count.set_text(str(len(genres)))
        stats_rating_count.set_text(str(len(ratings)))

        average_values = [row['avg_score'] for row in rows if isinstance(row['avg_score'], (int, float))]
        total_average = round(sum(average_values) / len(average_values), 2) if average_values else 0
        stats_average_score.set_text(str(total_average))

        chart_rows = sorted(
            [row for row in rows if isinstance(row['avg_score'], (int, float))],
            key=lambda item: item['avg_score'],
            reverse=True,
        )[:10]

        chart.options = {
            'tooltip': {'trigger': 'axis'},
            'xAxis': {
                'type': 'category',
                'axisLabel': {'interval': 0, 'rotate': 30},
                'data': [row['title'] for row in chart_rows],
            },
            'yAxis': {'type': 'value', 'name': 'Průměrné hodnocení'},
            'series': [
                {
                    'type': 'bar',
                    'name': 'Průměr',
                    'data': [row['avg_score'] for row in chart_rows],
                    'itemStyle': {'color': '#2563eb'},
                }
            ],
        }
        chart.update()

    def clear_form() -> None:
        nonlocal selected_film_id
        selected_film_id = None
        title_input.value = ''
        year_input.value = None
        genres_input.value = ''
        form_state_label.set_text('Režim: vytvoření nového filmu')

    def validate_form() -> dict[str, Any] | None:
        title = (title_input.value or '').strip()
        genres = [genre.strip() for genre in (genres_input.value or '').split(',') if genre.strip()]
        year_value = year_input.value

        if not title:
            ui.notify('Vyplň název filmu.', type='warning')
            return None
        if year_value is None:
            ui.notify('Vyplň rok vydání.', type='warning')
            return None
        if not genres:
            ui.notify('Zadej alespoň jeden žánr.', type='warning')
            return None

        return {
            'title': title,
            'year': int(year_value),
            'genres': genres,
        }

    async def save_film() -> None:
        payload = validate_form()
        if payload is None:
            return

        try:
            if selected_film_id is None:
                await api_request('POST', '/films/', json_data=payload)
                ui.notify('Film byl vytvořen.', type='positive')
            else:
                await api_request('PUT', f'/films/{selected_film_id}', json_data=payload)
                ui.notify('Film byl aktualizován.', type='positive')
        except httpx.HTTPError as exc:
            ui.notify(f'Uložení selhalo: {exc}', type='negative')
            return

        clear_form()
        await refresh_dashboard()

    async def delete_film() -> None:
        nonlocal selected_film_id
        if selected_film_id is None:
            ui.notify('Nejprve vyber film v tabulce.', type='warning')
            return

        try:
            await api_request('DELETE', f'/films/{selected_film_id}')
            ui.notify('Film byl smazán.', type='positive')
        except httpx.HTTPError as exc:
            ui.notify(f'Mazání selhalo: {exc}', type='negative')
            return

        clear_form()
        await refresh_dashboard()

    async def on_row_click(event) -> None:
        nonlocal selected_film_id
        row = event.args.get('data', {}) if isinstance(event.args, dict) else {}
        selected_film_id = row.get('id')
        title_input.value = row.get('title', '')
        year_input.value = row.get('year')
        genres_input.value = row.get('genres', '')
        form_state_label.set_text(f"Režim: úprava filmu ID {selected_film_id}")

    with ui.header().classes('items-center justify-between bg-slate-800 text-white'):
        ui.label('🎬 NiceGUI klient pro Film API').classes('text-h5')
        ui.button('Obnovit data', on_click=refresh_dashboard, icon='refresh').props('flat color=white')

    with ui.column().classes('w-full max-w-7xl mx-auto gap-6 p-6'):
        ui.label(f'Zdroj API: {API_BASE_URL}').classes('text-grey-7')

        with ui.row().classes('w-full gap-4'):
            with ui.card().classes('items-center min-w-40 bg-blue-50'):
                ui.label('Počet filmů').classes('text-subtitle2')
                stats_film_count = ui.label('0').classes('text-h4 text-blue-8')
            with ui.card().classes('items-center min-w-40 bg-green-50'):
                ui.label('Počet žánrů').classes('text-subtitle2')
                stats_genre_count = ui.label('0').classes('text-h4 text-green-8')
            with ui.card().classes('items-center min-w-40 bg-amber-50'):
                ui.label('Počet hodnocení').classes('text-subtitle2')
                stats_rating_count = ui.label('0').classes('text-h4 text-amber-8')
            with ui.card().classes('items-center min-w-40 bg-purple-50'):
                ui.label('Průměrné skóre').classes('text-subtitle2')
                stats_average_score = ui.label('0').classes('text-h4 text-purple-8')

        with ui.row().classes('w-full items-start gap-6 no-wrap'):
            with ui.card().classes('w-96 shrink-0 gap-3'):
                ui.label('CRUD formulář').classes('text-h6')
                form_state_label = ui.label('Režim: vytvoření nového filmu').classes('text-grey-7')
                title_input = ui.input('Název filmu').classes('w-full')
                year_input = ui.number('Rok vydání', precision=0, step=1).classes('w-full')
                genres_input = ui.input('Žánry').props('hint="např. Drama, Sci-Fi"').classes('w-full')

                with ui.row().classes('w-full gap-2'):
                    ui.button('Vytvořit / uložit', on_click=save_film, icon='save').classes('bg-primary text-white')
                    ui.button('Vymazat formulář', on_click=clear_form, icon='cleaning_services').props('outline')
                    ui.button('Smazat film', on_click=delete_film, icon='delete').props('color=negative')

                ui.separator()
                ui.markdown(
                    'Tato ukázka používá existující endpointy FastAPI pro `GET`, `POST`, `PUT` a `DELETE` nad filmy. '
                    'Výběr řádku v tabulce automaticky načte data do formuláře.'
                )

            with ui.card().classes('w-full gap-3'):
                ui.label('Přehled filmů').classes('text-h6')
                grid = ui.aggrid({
                    'defaultColDef': {
                        'sortable': True,
                        'filter': True,
                        'floatingFilter': True,
                        'resizable': True,
                    },
                    'columnDefs': [
                        {'headerName': 'ID', 'field': 'id', 'maxWidth': 90},
                        {'headerName': 'Název', 'field': 'title', 'flex': 2},
                        {'headerName': 'Rok', 'field': 'year', 'maxWidth': 110},
                        {'headerName': 'Žánry', 'field': 'genres', 'flex': 2},
                        {'headerName': 'Počet hodnocení', 'field': 'rating_count', 'maxWidth': 160},
                        {'headerName': 'Průměr', 'field': 'avg_score', 'maxWidth': 120},
                    ],
                    'rowData': [],
                    'rowSelection': 'single',
                    'animateRows': True,
                    'pagination': True,
                    'paginationPageSize': 8,
                }).classes('w-full h-[420px]')
                grid.on('rowClicked', on_row_click)

        with ui.card().classes('w-full gap-3'):
            ui.label('Top 10 filmů podle průměrného hodnocení').classes('text-h6')
            chart = ui.echart({
                'xAxis': {'type': 'category', 'data': []},
                'yAxis': {'type': 'value'},
                'series': [{'type': 'bar', 'data': []}],
            }).classes('w-full h-96')

    ui.timer(0.1, refresh_dashboard, once=True)


if __name__ in {'__main__', '__mp_main__'}:
    ui.run(title='NiceGUI Film API Demo', reload=False, port=NICEGUI_PORT)
