import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your_secret_key' # Change this
    # General Flask settings can go here
    DEBUG = True # Or False in production

    # Paramètres de journalisation (ces valeurs seront lues directement dans app.py)
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', None) # Chemin vers le fichier de log, ou None pour la console
    LOG_FORMAT = os.environ.get('LOG_FORMAT', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    # Paramètres de l'API (pour le serveur Flask)
    API_HOST = os.environ.get('API_HOST', '127.0.0.1')
    API_PORT = int(os.environ.get('API_PORT', 5000)) # Convertir en entier
    API_DEBUG = os.environ.get('API_DEBUG', 'True').lower() in ('true', '1', 't') # Convertir en booléen
