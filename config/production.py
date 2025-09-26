"""
Configuration pour l'environnement de production.

Ce fichier contient les paramètres de configuration spécifiques à l'environnement de production.
Il surcharge les paramètres par défaut définis dans default.py.
"""

from .default import * # Importe les paramètres par défaut

# Surcharge les paramètres par défaut pour la production
DEBUG = False  # Désactive le débogage en production
LOG_LEVEL = "INFO"  # Définit le niveau de journalisation sur INFO ou supérieur
# Configurez ici votre base de données de production
DB_ENGINE = "postgresql"
DB_NAME = "mrims_prod"
DB_USER = "produser"
DB_PASSWORD = "prodpassword"
DB_HOST = "db.example.com"  # Remplacez par l'hôte de votre base de données
DB_PORT = "5432"
SQLALCHEMY_DATABASE_URI = f"{DB_ENGINE}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Configuration de l'API
API_DEBUG = False  # Désactive le débogage de l'API en production

# Configuration de Celery (exemple pour la production)
CELERY_BROKER_URL = "redis://prod.example.com:6379/0"  # Utilisez un broker Redis de production
CELERY_RESULT_BACKEND = "redis://prod.example.com:6379/0"
