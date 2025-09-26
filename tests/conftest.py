import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from core.models import Base  # Importez votre base déclarative
from config.testing import SQLALCHEMY_DATABASE_URI  # Importez l'URI de test
from typing import Generator

# Utiliser l'URI de la base de données de test depuis le fichier de configuration
engine = create_engine(SQLALCHEMY_DATABASE_URI)
Session = sessionmaker(bind=engine)

@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    """
    Fixture de session de base de données pour les tests.
    Crée une nouvelle session pour chaque fonction de test,
    et effectue un rollback après la fin du test.
    """
    # Crée toutes les tables dans la base de données de test
    Base.metadata.create_all(engine)
    session = Session()
    yield session
    # Effectue un rollback de la session après chaque test pour isoler les tests
    session.rollback()
    session.close()
    Base.metadata.drop_all(engine)  # Supprime les tables après les tests
