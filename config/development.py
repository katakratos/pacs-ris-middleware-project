"""
Configuration pour l'environnement de développement.

Ce fichier contient les paramètres de configuration spécifiques à l'environnement de développement.
Il surcharge les paramètres par défaut définis dans default.py.
"""

from .default import * # Importe les paramètres par défaut

# Surcharge les paramètres par défaut pour le développement
DEBUG = True
LOG_LEVEL = "DEBUG"
DB_NAME = "mrims_dev.db"  # Utilisez une base de données distincte pour le développement
# Exemple de configuration de base de données PostgreSQL pour le développement
# DB_ENGINE = "postgresql"
# DB_NAME = "mrims_dev"
# DB_USER = "devuser"
# DB_PASSWORD = "devpassword"
# DB_HOST = "localhost"
# DB_PORT = "5432"
# SQLALCHEMY_DATABASE_URI = f"{DB_ENGINE}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_NAME}" #sqlite dev

# Configuration de l'API
API_DEBUG = True  # Active le débogage de l'API en mode développement

# Configuration de Celery (exemple)
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/0"
