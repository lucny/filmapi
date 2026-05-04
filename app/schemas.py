# Tento soubor definuje Pydantic modely pro validaci dat a serializaci.
# Pydantic se používá pro validaci dat a serializaci ve FastAPI.
# Pydantic modely jsou třídy, které definují strukturu dat, jež očekáváme v API požadavcích a odpovědích.
# Validace dat pomocí Pydantic modelů zajišťuje, že data, která přijímáme a odesíláme, jsou ve správném formátu a obsahují všechny potřebné informace.
# Serializace dat pomocí Pydantic modelů umožňuje snadné převádění mezi Python objekty a JSON formátem, který se používá pro komunikaci v API.
# Import potřebných knihoven
from pydantic import BaseModel, EmailStr
from typing import List


# Třídy pro Pydantic modely
# Tyto třídy slouží k validaci a serializaci dat pro API
# Třída pro uživatele
class UserCreate(BaseModel):
    nickname: str
    password: str
    # EmailStr je typ z Pydantic, který zajišťuje, že hodnota je platný email.
    # Pokud se pokusíte vytvořit instanci UserCreate s neplatným emailem, Pydantic vyvolá chybu.
    email: EmailStr
    first_name: str
    last_name: str
    birth_date: str  # nebo datetime


# Třída pro žánr
class GenreCreate(BaseModel):
    name: str


# Třída pro film
class FilmCreate(BaseModel):
    title: str
    year: int
    genres: List[str]


# Třída pro hodnocení
class RatingCreate(BaseModel):
    user_id: int
    score: float
    film_id: int