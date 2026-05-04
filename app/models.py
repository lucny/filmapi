# Definice modelů pro SQLAlchemy
# Tento soubor definuje modely pro databázi pomocí SQLAlchemy ORM.
# Používá se pro definici tabulek a jejich vztahů v databázi.
# Import potřebných knihoven
from sqlalchemy import Table, Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

# Mezivztahová tabulka
# Tato tabulka slouží k vytvoření mnohonásobného vztahu mezi filmy a žánry.
# Každý film může patřit do více žánrů a každý žánr může být přiřazen k více filmům.
# Tabulka obsahuje dva sloupce: film_id a genre_id, které jsou cizími klíči odkazujícími na tabulky films a genres.
# Base.metadata je objekt, který obsahuje metadata pro všechny modely definované pomocí SQLAlchemy ORM.
# Tato mezivztahová tabulka je definována pomocí funkce Table, která umožňuje vytvořit tabulku bez potřeby definovat pro ni
# samostatnou třídu.
film_genres = Table(
    "film_genres",
    Base.metadata,
    Column("film_id", Integer, ForeignKey("films.id")),
    Column("genre_id", Integer, ForeignKey("genres.id"))
)

# Definice modelů pro SQLAlchemy
# Třída pro film, která dědí z Base, což znamená, že bude reprezentovat tabulku v databázi.
# Tato třída reprezentuje tabulku "films" v databázi. Obsahuje sloupce id, title, year a vztahy k žánrům a hodnocením.
# relationship je funkce, která umožňuje definovat vztahy mezi tabulkami. V tomto případě definujeme vztah mezi filmy a žánry
# pomocí mezivztahové tabulky film_genres.
# Také definujeme vztah mezi filmy a hodnoceními, což umožňuje snadný přístup k hodnocením pro každý film.
# back_populates je argument, který se používá k definování obousměrného vztahu mezi dvěma modely.
class Film(Base):
    __tablename__ = "films"
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    year = Column(Integer)
    genres = relationship("Genre", secondary=film_genres, back_populates="films")
    ratings = relationship("Rating", back_populates="film")


# Třída pro žánr
class Genre(Base):
    __tablename__ = "genres"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    films = relationship("Film", secondary=film_genres, back_populates="genres")


# Třída pro uživatele
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    nickname = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    first_name = Column(String)
    last_name = Column(String)
    birth_date = Column(String)
    ratings = relationship("Rating", back_populates="user")


# Třída pro hodnocení
# Tato třída reprezentuje tabulku "ratings" v databázi. Obsahuje sloupce id, score, film_id a user_id, které jsou cizími klíči odkazujícími na tabulky films a users.
class Rating(Base):
    __tablename__ = "ratings"
    id = Column(Integer, primary_key=True)
    score = Column(Integer)
    # Definice cizích klíčů pro film_id a user_id, které odkazují na tabulky films a users.
    # Tyto cizí klíče umožňují vytvoření vztahu mezi hodnoceními, filmy a uživateli.
    film_id = Column(Integer, ForeignKey("films.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    # Definice vztahů k filmům a uživatelům pomocí relationship. back_populates
    # se používá k definování obousměrného vztahu mezi modely.
    film = relationship("Film", back_populates="ratings")
    user = relationship("User", back_populates="ratings")