# Tento soubor obsahuje hlavní logiku pro spuštění aplikace a definici endpointů.
# Import potřebných knihoven
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
# Import modelů, schémat a databáze z aplikace
from app import models, schemas, database

# Proměnná app je instance FastAPI
# Tato instance slouží jako hlavní objekt pro definici API a jeho endpointů.
app = FastAPI()
# Vytvoření databáze a tabulek
# Tato část kódu zajišťuje, že všechny tabulky definované v modelech budou vytvořeny v databázi,
# pokud ještě neexistují.
# models.Base.metadata.create_all(bind=database.engine) vytvoří všechny tabulky definované v modelech,
# které jsou děděny z Base, pomocí připojení k databázi specifikovanému v database.engine.
models.Base.metadata.create_all(bind=database.engine)

# Definice závislosti pro získání databázové session
# Tato funkce slouží jako závislost pro získání databázové session,
# která bude použita v endpointech pro komunikaci s databází.
def get_db():
    db = database.SessionLocal()
    try:
        # Zde se provádí inicializace databáze, yield se používá pro vrácení databázové session
        # yield umožňuje, aby se kód po yield spustil až po dokončení práce s databázovou session v endpointu.
        yield db
    finally:
        # Zde se zavře databázová session
        db.close()


# Definice endpointů pro API
# Endpoint pro vytvoření filmu
# Tento endpoint přijímá POST požadavek na URL "/films/" a očekává data ve formátu FilmCreate,
# která jsou validována pomocí Pydantic modelu FilmCreate.
# @app.post("/films/") je dekorátor:
# Obecně se dekorátory používají k přidání funkcionality k funkcím, aniž by bylo potřeba měnit jejich kód.
# V tomto případě dekorátor @app.post("/films/") říká FastAPI, že funkce create_film bude zpracovávat
# POST požadavky na URL "/films/".
# Funkce create_film přijímá dva argumenty: film, který je typu FilmCreate a db, který je typu Session.
@app.post("/films/")
def create_film(film: schemas.FilmCreate, db: Session = Depends(get_db)):
    # Nejprve zpracujeme žánry, které jsou součástí dat pro vytvoření filmu.
    # Pro každý název žánru v seznamu film.genres se pokusíme najít existující záznam v databázi.
    genre_objs = []
    for genre_name in film.genres:
        # db.query(models.Genre).filter_by(name=genre_name).first() se pokusí najít první záznam v tabulce genres,
        # který má název shodný s genre_name. Pokud takový záznam existuje, vrátí ho, jinak vrátí None.
        genre = db.query(models.Genre).filter_by(name=genre_name).first()
        # Pokud žánr s daným názvem neexistuje, vytvoříme nový záznam pro tento žánr, přidáme ho do databáze,
        if not genre:
            # models.Genre(name=genre_name) vytvoří nový objekt žánru s názvem genre_name.
            genre = models.Genre(name=genre_name)
            # db.add(genre) přidá tento nový objekt žánru do databázové session, což znamená, že je připraven k uložení do databáze.
            db.add(genre)
            # db.commit() uloží všechny změny provedené v databázové session do databáze.
            # V tomto případě to znamená, že nový žánr bude uložen do tabulky genres.
            db.commit()
            # db.refresh(genre) načte aktuální stav objektu žánru z databáze, včetně jeho ID,
            # které bylo přiřazeno po uložení.
            db.refresh(genre)
        # Po zajištění, že máme objekt žánru (buď existující, nebo nový), přidáme tento objekt do seznamu genre_objs,
        # který bude použit pro vytvoření filmu.
        genre_objs.append(genre)

    # Po zpracování všech žánrů vytvoříme nový záznam pro film pomocí modelu Film,
    # kde title a year jsou nastaveny z dat přijatých v požadavku a genres jsou nastaveny na seznam objektů žánrů,
    # které jsme právě zpracovali.
    new_film = models.Film(title=film.title, year=film.year, genres=genre_objs)
    db.add(new_film)
    db.commit()
    db.refresh(new_film)
    return new_film


# Endpoint pro vytvoření uživatele
@app.post("/users/")
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Vytvoříme nový záznam pro uživatele pomocí modelu User, kde všechny atributy jsou nastaveny z dat přijatých v požadavku.
    # **user.dict() se používá k rozbalení slovníku, který je vytvořen z Pydantic modelu UserCreate,
    # do argumentů pro konstruktor modelu User.
    new_user = models.User(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


# Endpoint pro vytvoření hodnocení
@app.post("/ratings/")
def rate_film(rating: schemas.RatingCreate, db: Session = Depends(get_db)):
    new_rating = models.Rating(**rating.dict())
    db.add(new_rating)
    db.commit()
    db.refresh(new_rating)
    return new_rating

# Endpointy pro získání všech filmů, uživatelů a hodnocení
@app.get("/films/")
def list_films(db: Session = Depends(get_db)):
    return db.query(models.Film).all()

@app.get("/ratings/")
def list_ratings(db: Session = Depends(get_db)):
    return db.query(models.Rating).all()

@app.get("/users/")
def list_users(db: Session = Depends(get_db)):
    return db.query(models.User).all()

@app.get("/genres/")
def list_genres(db: Session = Depends(get_db)):
    return db.query(models.Genre).all()

@app.get("/films/{film_id}")
def get_film(film_id: int, db: Session = Depends(get_db)):
    return db.query(models.Film).filter(models.Film.id == film_id).first()

@app.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    return db.query(models.User).filter(models.User.id == user_id).first()

@app.get("/ratings/{rating_id}")
def get_rating(rating_id: int, db: Session = Depends(get_db)):
    return db.query(models.Rating).filter(models.Rating.id == rating_id).first()

@app.get("/genres/{genre_id}")
def get_genre(genre_id: int, db: Session = Depends(get_db)):
    return db.query(models.Genre).filter(models.Genre.id == genre_id).first()

@app.get("/films/{film_id}/ratings/")
def get_film_ratings(film_id: int, db: Session = Depends(get_db)):
    return db.query(models.Rating).filter(models.Rating.film_id == film_id).all()

@app.get("/users/{user_id}/ratings/")
def get_user_ratings(user_id: int, db: Session = Depends(get_db)):
    return db.query(models.Rating).filter(models.Rating.user_id == user_id).all()

@app.get("/genres/{genre_id}/films/")
def get_genre_films(genre_id: int, db: Session = Depends(get_db)):
    genre = db.query(models.Genre).filter(models.Genre.id == genre_id).first()
    return genre.films if genre else []

@app.get("/films/{film_id}/genres/")
def get_film_genres(film_id: int, db: Session = Depends(get_db)):
    film = db.query(models.Film).filter(models.Film.id == film_id).first()
    return film.genres if film else []

@app.delete("/films/{film_id}")
def delete_film(film_id: int, db: Session = Depends(get_db)):
    film = db.query(models.Film).filter(models.Film.id == film_id).first()
    if film:
        db.delete(film)
        db.commit()
        return {"message": "Film deleted"}
    return {"message": "Film not found"}

@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()
        return {"message": "User deleted"}
    return {"message": "User not found"}

@app.delete("/ratings/{rating_id}")
def delete_rating(rating_id: int, db: Session = Depends(get_db)):
    rating = db.query(models.Rating).filter(models.Rating.id == rating_id).first()
    if rating:
        db.delete(rating)
        db.commit()
        return {"message": "Rating deleted"}
    return {"message": "Rating not found"}

@app.delete("/genres/{genre_id}")
def delete_genre(genre_id: int, db: Session = Depends(get_db)):
    genre = db.query(models.Genre).filter(models.Genre.id == genre_id).first()
    if genre:
        db.delete(genre)
        db.commit()
        return {"message": "Genre deleted"}
    return {"message": "Genre not found"}

@app.put("/films/{film_id}")
def update_film(film_id: int, film: schemas.FilmCreate, db: Session = Depends(get_db)):
    existing_film = db.query(models.Film).filter(models.Film.id == film_id).first()
    if not existing_film:
        return {"message": "Film not found"}

    existing_film.title = film.title
    existing_film.year = film.year

    genre_objs = []
    for genre_name in film.genres:
        genre = db.query(models.Genre).filter_by(name=genre_name).first()
        if not genre:
            genre = models.Genre(name=genre_name)
            db.add(genre)
            db.commit()
            db.refresh(genre)
        genre_objs.append(genre)

    existing_film.genres = genre_objs
    db.commit()
    db.refresh(existing_film)
    return existing_film

@app.put("/users/{user_id}")
def update_user(user_id: int, user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not existing_user:
        return {"message": "User not found"}

    existing_user.nickname = user.nickname
    existing_user.password = user.password
    existing_user.email = user.email
    existing_user.first_name = user.first_name
    existing_user.last_name = user.last_name
    existing_user.birth_date = user.birth_date

    db.commit()
    db.refresh(existing_user)
    return existing_user

@app.put("/ratings/{rating_id}")
def update_rating(rating_id: int, rating: schemas.RatingCreate, db: Session = Depends(get_db)):
    existing_rating = db.query(models.Rating).filter(models.Rating.id == rating_id).first()
    if not existing_rating:
        return {"message": "Rating not found"}

    existing_rating.score = rating.score
    existing_rating.film_id = rating.film_id
    existing_rating.user_id = rating.user_id

    db.commit()
    db.refresh(existing_rating)
    return existing_rating

@app.put("/genres/{genre_id}")
def update_genre(genre_id: int, genre: schemas.GenreCreate, db: Session = Depends(get_db)):
    existing_genre = db.query(models.Genre).filter(models.Genre.id == genre_id).first()
    if not existing_genre:
        return {"message": "Genre not found"}

    existing_genre.name = genre.name

    db.commit()
    db.refresh(existing_genre)
    return existing_genre