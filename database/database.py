from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# URL de la base de données (à adapter)
# Utilisation de SQLite
SQLALCHEMY_DATABASE_URL = "sqlite:///./instance/pacs.db"  # Chemin relatif vers un fichier SQLite

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)  # Pour SQLite, check_same_thread est nécessaire dans certains cas
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def create_db():
    """
    Crée les tables dans la base de données SQLite.
    """
    engine = create_engine(SQLALCHEMY_DATABASE_URL)  # Re-créez l'engine ici
    Base.metadata.create_all(engine)
    print("Base de données créée !")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


if __name__ == '__main__':
    create_db()        