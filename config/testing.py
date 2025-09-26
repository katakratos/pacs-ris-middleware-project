"""
Configuration pour l'environnement de test.

Ce fichier contient les paramètres de configuration spécifiques à l'environnement de test.
Il surcharge les paramètres par défaut définis dans default.py.
"""

from .default import * # Importe les paramètres par défaut

# Surcharge les paramètres par défaut pour les tests
TESTING = True
LOG_LEVEL = "DEBUG"  # Peut-être plus verbeux pour les tests
DB_NAME = "mrims_test.db"  # Utilisez une base de données en mémoire ou un fichier distinct pour les tests
SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_NAME}" #sqlite test
# Configuration de la journalisation pour les tests (peut-être un fichier distinct)
# LOG_FILE = "logs/test.log"

# Configuration de l'API
API_DEBUG = True #laisser True pour les tests d'intégration

# Configuration de Celery
CELERY_ALWAYS_EAGER = True #pour que celery s'execute synchronous dans les tests
CELERY_BROKER_URL = "memory://"
CELERY_RESULT_BACKEND = "memory://"