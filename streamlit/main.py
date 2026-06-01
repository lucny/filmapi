import os
from collections import defaultdict
from typing import Any

import altair as alt
import httpx
import pandas as pd
import streamlit as st

# Základní URL API je možné přepsat proměnnou prostředí FILM_API_URL.
# Díky tomu lze jednoduše přepnout mezi lokálním serverem, stagingem nebo produkcí.
API_BASE_URL = os.getenv('FILM_API_URL', 'http://127.0.0.1:8000')
# Jednotný timeout pro všechna HTTP volání do backendu.
# Chrání UI před „zamrznutím“ při nedostupném API.
TIMEOUT = 10.0


# Globální nastavení stránky Streamlit aplikace.
st.set_page_config(page_title='Streamlit + Film API', page_icon='🎬', layout='wide')


def api_request(method: str, path: str, json_data: dict[str, Any] | None = None) -> Any:
    """Provede HTTP požadavek na Film API a vrátí JSON odpověď.

    - Vytváří krátce žijícího HTTP klienta s přednastaveným `base_url` a timeoutem.
    - Při chybových stavech (4xx/5xx) vyvolá výjimku přes `raise_for_status()`.
    - U odpovědí bez těla (typicky DELETE) vrací `None`.
    """
    with httpx.Client(base_url=API_BASE_URL, timeout=TIMEOUT) as client:
        response = client.request(method, path, json=json_data)
        response.raise_for_status()
        if not response.content:
            return None
        return response.json()


def fetch_dashboard_data() -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Načte základní datové sady pro dashboard (filmy, hodnocení, žánry)."""
    films = api_request('GET', '/films/') or []
    ratings = api_request('GET', '/ratings/') or []
    genres = api_request('GET', '/genres/') or []
    return films, ratings, genres


def enrich_films(films: list[dict[str, Any]], ratings: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Připraví „obohacené“ řádky filmů pro tabulku a graf.

    Funkce:
    1) seskupí hodnocení podle ID filmu,
    2) dopočítá počet hodnocení a průměr,
    3) pro každý film načte seznam jeho žánrů,
    4) vrátí normalizovanou strukturu vhodnou pro pandas DataFrame.
    """
    # `ratings_by_film` drží seznam všech skóre pro konkrétní film.
    # Používáme `defaultdict(list)`, aby nebylo nutné inicializovat klíče ručně.
    ratings_by_film: dict[int, list[float]] = defaultdict(list)
    for rating in ratings:
        film_id = rating.get('film_id')
        score = rating.get('score')
        # Bereme pouze validní číselná hodnocení a validní integer ID filmu.
        if isinstance(film_id, int) and isinstance(score, (int, float)):
            ratings_by_film[film_id].append(float(score))

    rows: list[dict[str, Any]] = []
    for film in films:
        try:
            # Endpoint vrací žánry konkrétního filmu; při chybě pokračujeme bez nich.
            genre_response = api_request('GET', f"/films/{film['id']}/genres/") or []
        except httpx.HTTPError:
            genre_response = []

        # Vytvoření čitelného textu žánrů pro zobrazení v tabulce.
        genres = ', '.join(genre.get('name', '') for genre in genre_response if isinstance(genre, dict))
        scores = ratings_by_film.get(film['id'], [])
        # Průměr zaokrouhlujeme na 2 desetinná místa, pokud film má alespoň jedno hodnocení.
        avg_score = round(sum(scores) / len(scores), 2) if scores else None

        rows.append(
            {
                'id': film['id'],
                'title': film.get('title', ''),
                'year': film.get('year', ''),
                'genres': genres,
                'rating_count': len(scores),
                'avg_score': avg_score,
            }
        )
    return rows


def reset_form() -> None:
    """Vrátí formulář do výchozího stavu pro vytvoření nového filmu."""
    st.session_state.selected_film_id = None
    st.session_state.form_title = ''
    st.session_state.form_year = 2000
    st.session_state.form_genres = ''


def fill_form_from_row(row: dict[str, Any]) -> None:
    """Naplní formulář daty vybraného řádku z tabulky (editace existujícího filmu)."""
    st.session_state.selected_film_id = row.get('id')
    st.session_state.form_title = row.get('title', '')
    st.session_state.form_year = int(row.get('year') or 2000)
    st.session_state.form_genres = row.get('genres', '')


def validate_payload() -> dict[str, Any] | None:
    """Zvaliduje a připraví payload pro API.

    Vrací `None`, pokud nejsou splněny minimální podmínky formuláře,
    a zároveň zobrazí uživateli varování v UI.
    """
    title = st.session_state.form_title.strip()
    # Žánry zadává uživatel jako CSV text; převádíme je na pole stringů.
    genres = [genre.strip() for genre in st.session_state.form_genres.split(',') if genre.strip()]
    year = st.session_state.form_year

    if not title:
        st.warning('Vyplň název filmu.')
        return None
    if not genres:
        st.warning('Zadej alespoň jeden žánr.')
        return None

    return {'title': title, 'year': int(year), 'genres': genres}


def save_film() -> None:
    """Vytvoří nový film nebo uloží změny existujícího filmu podle stavu formuláře."""
    payload = validate_payload()
    if payload is None:
        return

    try:
        # Pokud není vybrané ID, jde o CREATE (POST), jinak UPDATE (PUT).
        if st.session_state.selected_film_id is None:
            api_request('POST', '/films/', json_data=payload)
            st.success('Film byl vytvořen.')
        else:
            api_request('PUT', f"/films/{st.session_state.selected_film_id}", json_data=payload)
            st.success('Film byl upraven.')
        reset_form()
    except httpx.HTTPError as exc:
        st.error(f'Uložení selhalo: {exc}')


def delete_film() -> None:
    """Smaže právě vybraný film ve formuláři."""
    film_id = st.session_state.selected_film_id
    if film_id is None:
        st.warning('Nejprve vyber film v tabulce.')
        return

    try:
        api_request('DELETE', f'/films/{film_id}')
        st.success('Film byl smazán.')
        reset_form()
    except httpx.HTTPError as exc:
        st.error(f'Mazání selhalo: {exc}')


# Při prvním načtení stránky inicializujeme klíče session stavu formuláře.
if 'selected_film_id' not in st.session_state:
    reset_form()

# Hlavní hlavička aplikace a informace o cílovém API serveru.
st.title('🎬 Streamlit klient pro Film API')
st.caption(f'Zdroj API: {API_BASE_URL}')

try:
    # Načtení dat pro tabulku, metriky i graf.
    films, ratings, genres = fetch_dashboard_data()
    rows = enrich_films(films, ratings)
except httpx.HTTPError as exc:
    # Pokud API není dostupné, ukončíme render stránky po zobrazení chyby.
    st.error(f'Nepodařilo se načíst data z API: {exc}')
    st.stop()

# DataFrame je centrální zdroj pro tabulku, metriky a graf.
row_df = pd.DataFrame(rows)
metric_average = (
    round(row_df['avg_score'].dropna().mean(), 2)
    if not row_df.empty and 'avg_score' in row_df.columns
    else 0
)

# Přehledové KPI metriky v horní části stránky.
metric1, metric2, metric3, metric4 = st.columns(4)
metric1.metric('Počet filmů', len(films))
metric2.metric('Počet žánrů', len(genres))
metric3.metric('Počet hodnocení', len(ratings))
metric4.metric('Průměrné skóre', metric_average)

# Layout rozdělíme na levý panel (formulář) a pravý panel (tabulka).
left_col, right_col = st.columns([1, 2])

with left_col:
    st.subheader('CRUD formulář')
    # Režim formuláře je odvozen od toho, zda je vybraný konkrétní film.
    mode_text = 'vytvoření nového filmu' if st.session_state.selected_film_id is None else f'úprava filmu ID {st.session_state.selected_film_id}'
    st.caption(f'Režim: {mode_text}')

    # Ovládací prvky formuláře jsou napojené přes `key` na `st.session_state`.
    st.text_input('Název filmu', key='form_title')
    st.number_input('Rok vydání', min_value=1888, max_value=2100, step=1, key='form_year')
    st.text_input('Žánry', key='form_genres', help='Např. Drama, Sci-Fi, Thriller')

    # Akce formuláře: uložit, resetovat pole, smazat vybraný film.
    action1, action2, action3 = st.columns(3)
    with action1:
        if st.button('Vytvořit / uložit', use_container_width=True):
            save_film()
            # Rerun zajistí okamžité překreslení tabulky/metrik po změně dat.
            st.rerun()
    with action2:
        if st.button('Vymazat formulář', use_container_width=True):
            reset_form()
            st.rerun()
    with action3:
        if st.button('Smazat film', use_container_width=True, type='secondary'):
            delete_film()
            st.rerun()

    st.info('Vyber řádek v tabulce vpravo. Data se načtou do formuláře a můžeš je upravit nebo smazat.')

with right_col:
    st.subheader('Přehled filmů')
    if row_df.empty:
        st.info('Zatím nejsou k dispozici žádné filmy.')
    else:
        # Interaktivní tabulka podporuje výběr jednoho řádku.
        # `on_select='rerun'` způsobí refresh UI po kliknutí na řádek.
        selection = st.dataframe(
            row_df,
            use_container_width=True,
            hide_index=True,
            on_select='rerun',
            selection_mode='single-row',
            column_config={
                'id': st.column_config.NumberColumn('ID', width='small'),
                'title': st.column_config.TextColumn('Název', width='large'),
                'year': st.column_config.NumberColumn('Rok', width='small'),
                'genres': st.column_config.TextColumn('Žánry', width='large'),
                'rating_count': st.column_config.NumberColumn('Počet hodnocení', width='medium'),
                'avg_score': st.column_config.NumberColumn('Průměr', format='%.2f'),
            },
        )

        # Streamlit vrací index(y) vybraných řádků; mapujeme je zpět na původní `rows`.
        selected_rows = selection.selection.get('rows', []) if hasattr(selection, 'selection') else []
        if selected_rows:
            selected_index = selected_rows[0]
            fill_form_from_row(rows[selected_index])
            st.caption(f"Vybraný film: {rows[selected_index]['title']}")

# Sloupcový graf Top 10 filmů podle průměrného hodnocení.
# Do grafu zahrnujeme pouze filmy s dostupným `avg_score`.
st.subheader('Top 10 filmů podle průměrného hodnocení')
if row_df.empty:
    st.info('Graf není k dispozici.')
else:
    chart_df = row_df.dropna(subset=['avg_score']).sort_values('avg_score', ascending=False).head(10)
    if chart_df.empty:
        st.info('Graf není k dispozici, protože nejsou žádná hodnocení.')
    else:
        # Altair je zde použit pro jednoduchou a dobře čitelnou deklaraci grafu.
        chart = (
            alt.Chart(chart_df)
            .mark_bar(color='#2563eb')
            .encode(
                x=alt.X('title:N', sort='-y', title='Film'),
                y=alt.Y('avg_score:Q', title='Průměrné hodnocení'),
                tooltip=['title', 'year', 'genres', 'rating_count', 'avg_score'],
            )
            .properties(height=420)
        )
        st.altair_chart(chart, use_container_width=True)
