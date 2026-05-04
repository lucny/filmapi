from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Nastavení URL pro SQLite databázi, která bude uložena v souboru films.db v aktuálním adresáři
# Tři lomítka (///) znamenají, že se jedná o relativní cestu k souboru, zatímco čtyři lomítka (////) by znamenaly absolutní cestu.
SQLALCHEMY_DATABASE_URL = "sqlite:///./films.db"

# Vytvoření SQLAlchemy engine pro připojení k databázi. Pro SQLite je potřeba nastavit connect_args={"check_same_thread": False}, aby bylo možné používat více vláken.
# Toto nastavení je důležité, protože FastAPI může spouštět více vláken pro zpracování požadavků, a SQLite standardně neumožňuje přístup z více vláken.
# Multi-threading může být problémem pro SQLite, protože SQLite není navržena pro vysokou konkurenci.
# Pokud byste chtěli použít SQLite v produkčním prostředí s vysokou zátěží, doporučuji zvážit použití jiné databáze, jako je PostgreSQL nebo MySQL.
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
# Vytvoření sessionmaker, který bude sloužit k vytváření nových session pro komunikaci s databází.
# SessionLocal je třída, která bude používaná pro vytváření instancí session.
# SessionLocal je nastaven tak, aby používal engine, který jsme vytvořili výše.
# Když vytvoříte instanci SessionLocal, získáte session, která je připojena k naší SQLite databázi.
# Používání session umožňuje provádět operace s databází, jako je přidávání, aktualizace, mazání a dotazování dat.
SessionLocal = sessionmaker(bind=engine)
# Vytvoření základní třídy pro modely, která bude sloužit jako základ pro všechny modely definované pomocí SQLAlchemy ORM.
# Tato třída obsahuje metadata, která jsou potřebná pro definici tabulek a jejich vztahů v databázi.
# declarative_base() je funkce, která vrací základní třídu pro všechny modely.
# Když definujete model, který dědí z Base, tento model bude automaticky registrován v metadatech
# a bude připraven pro vytvoření tabulky v databázi.
Base = declarative_base()
