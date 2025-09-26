"""
Configuration par défaut pour l'application MRIMS Middleware.

Ce fichier contient les paramètres de configuration par défaut qui sont utilisés
si aucun fichier de configuration spécifique à l'environnement n'est fourni.
"""

# Informations générales sur l'application
APP_NAME = "MRIMS Middleware"
VERSION = "1.0.0"
DESCRIPTION = "Middleware pour la gestion et l'échange de données médicales (DICOM, HL7)"

# Configuration de la base de données
# Par défaut, utilisez une base de données SQLite en mémoire pour un démarrage facile.
# Pour une utilisation en production, remplacez ceci par une configuration de base de données appropriée.
DB_ENGINE = "sqlite"
DB_NAME = "middleware.db"  # ou un chemin de fichier, par exemple "mrims.db"
DB_HOST = ""
DB_PORT = ""
DB_USER = ""
DB_PASSWORD = ""

# Vous pouvez aussi utiliser une URL de base de données SQLAlchemy directement :
# SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
SQLALCHEMY_DATABASE_URI = f"{DB_ENGINE}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Configuration de la journalisation
LOG_LEVEL = "DEBUG"  # Peut être DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = None  # None pour la sortie standard, ou un chemin de fichier pour écrire dans un fichier

# Configuration DICOM
DICOM_AE_TITLE = "MRIMS_MIDDLEWARE"
DICOM_LISTENER_PORT = 11112  # Port par défaut pour l'écoute des connexions DICOM
DICOM_HOST = "192.168.43.194" #écoute sur toutes les interfaces

# Configuration HL7
HL7_LISTENER_PORT = 2575  # Port par défaut pour l'écoute des connexions HL7
HL7_HOST = "192.168.43.194"
HL7_ENCODING = "utf-8"
HL7_ACKNOWLEDGEMENT_TIMEOUT = 10 # Nombre de secondes pour attendre un ACK

# Configuration de l'API (si vous utilisez un framework web comme Flask)
API_HOST = "127.0.0.1"
API_PORT = 5000
API_DEBUG = True  # À désactiver en production !

# Configuration des tâches en arrière-plan (par exemple, Celery)
CELERY_BROKER_URL = "redis://localhost:6379/0"  # URL du broker Redis
CELERY_RESULT_BACKEND = "redis://localhost:6379/0"  # URL du backend de résultats

# CORS configuration (Cross-Origin Resource Sharing)
CORS_ORIGINS = ["*"]  # Autoriser toutes les origines (à configurer de manière appropriée pour la production)
CORS_ALLOW_METHODS = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
CORS_ALLOW_HEADERS = ["Content-Type", "Authorization"]

# Divers
SECRET_KEY = "your_secret_key"  # Changez ceci pour une clé secrète forte en production
DATA_DIR = "/data" # Emplacement pour stocker les fichiers de données (par exemple, les images DICOM)


THAIRIS_LOGIN_URL = "http://localhost/thairis/login.php" # URL de la page de connexion ThaiRIS
THAIRIS_ORDER_URL = "http://localhost/thairis/ordercart.php" # URL pour envoyer les commandes d'examen
THAIRIS_USERNAME = "admin"
THAIRIS_PASSWORD = "admin123;"