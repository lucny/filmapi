import json
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app import models

with open("test_data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

db: Session = SessionLocal()

# Vložení uživatelů
users_by_nickname = {}
for u in data["users"]:
    existing_user = db.query(models.User).filter_by(nickname=u["nickname"]).first()
    if not existing_user:
        new_user = models.User(**u)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        users_by_nickname[u["nickname"]] = new_user
    else:
        users_by_nickname[u["nickname"]] = existing_user

# Vložení filmů a žánrů
films_by_title = {}
for film_data in data["films"]:
    genre_objs = []
    for genre_name in film_data["genres"]:
        genre = db.query(models.Genre).filter_by(name=genre_name).first()
        if not genre:
            genre = models.Genre(name=genre_name)
            db.add(genre)
            db.commit()
            db.refresh(genre)
        genre_objs.append(genre)
    film = db.query(models.Film).filter_by(title=film_data["title"]).first()
    if not film:
        film = models.Film(title=film_data["title"], year=film_data["year"], genres=genre_objs)
        db.add(film)
        db.commit()
        db.refresh(film)
    films_by_title[film_data["title"]] = film

# Vložení hodnocení
for r in data["ratings"]:
    user = users_by_nickname.get(r["user_nickname"])
    film = films_by_title.get(r["film_title"])
    if user and film:
        rating = models.Rating(user_id=user.id, film_id=film.id, score=r["score"])
        db.add(rating)
        db.commit()

db.close()
print("✅ Testovací data byla úspěšně načtena.")