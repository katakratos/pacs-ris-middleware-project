from flask import Flask, jsonify
from http import HTTPStatus
import logging
from sqlalchemy import create_engine
from database.database import SessionLocal, SQLALCHEMY_DATABASE_URL, Base
from config.config import Config
from core import routes # Importez le fichier routes.py
from flasgger import Swagger
from flask_cors import CORS

from core.mpm.mpm import MiddlewareProcessManager # à vérifier
from core.dicom.listener import DicomListener # à vérifier
from config import default # à vérifier
import threading
import time

from core.hl7.listener import Hl7Listener # à vérifier

import logging

logging.basicConfig(level=logging.DEBUG, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
# Créer un logger
logger = logging.getLogger(__name__)

config_obj = Config()

# Initialiser l'application Flask
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# app.config['SWAGGER'] = {
#     'title': "My MRIMS_MIDDLEWARE",
#     'version': '1.0.0',
#     'openapi': '3.0.2',
#     # This is the crucial part: ensure it points to the correct directory
#     'APISPEC_YAML_DIR': 'core/api_docs/' 
# }
# swagger = Swagger(app)

# NEW FLASGGER CONFIGURATION
swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": 'apispec_1',
            "route": '/apispec_1.json',
            "rule_filter": lambda rule: True,  # all in
            "model_filter": lambda tag: True,  # all in
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "strip_docstring": False,
    "description": "API pour le Middleware PACS-RIS",
    "title": "My MRIMS_MIDDLEWARE", # From your app.config
    "version": "1.0.0", # From your app.config
    "openapi": "3.0.2", # From your app.config
    "termsOfService": "http://your-terms-of-service.com",
    "basePath": "/api", # Assuming your blueprint is at /api
    "consumes": ["application/json"],
    "produces": ["application/json"],
    # This points to your template file
    "template_file": "./core/api_docs/swagger_template.yml" # IMPORTANT: Adjust path if needed
}

# IMPORTANT: Initialize Flasgger with the config
swagger = Swagger(app, config=swagger_config)

CORS(app)
# Configuration de la base de données SQLAlchemy
engine = create_engine(SQLALCHEMY_DATABASE_URL)
# Base.metadata.create_all(engine)  # Créer les tables de la base de données

# Enregistrer le Blueprint
app.register_blueprint(routes.bp)  # Enregistrez le Blueprint ici



# Fonction pour gérer les erreurs de base de données
def handle_database_error(error):
    """Gère les erreurs inattendues de la base de données."""
    session = SessionLocal()
    session.rollback()  # Annule la transaction
    session.close()
    # logger.error(f"Erreur de base de données : {error}")
    return jsonify({"error": "Une erreur de base de données s'est produite. Veuillez réessayer plus tard."}), HTTPStatus.INTERNAL_SERVER_ERROR

app.register_error_handler(Exception, handle_database_error)



if __name__ == '__main__':
   
    mpm_instance = MiddlewareProcessManager(SessionLocal)
    
    def start_dicom_listener():
        dicom_listener = DicomListener(port=default.DICOM_LISTENER_PORT, mpm=mpm_instance)
        dicom_listener.start()
    
    def start_hl7_listener():
        hl7_listener = Hl7Listener(port=default.HL7_LISTENER_PORT, mpm=mpm_instance)
        hl7_listener.start()

    # Thread pour l'écouteur HL7
    hl7_thread = threading.Thread(target=start_hl7_listener, daemon=True)
    hl7_thread.start()
    print("L'écouteur hl7 est en cours d'exécution. Appuyez sur Ctrl+C pour quitter.")
    
    # Thread pour l'écouteur DICOM    
    dicom_thread = threading.Thread(target=start_dicom_listener)
    dicom_thread.daemon = True
    dicom_thread.start()
    
    print("L'écouteur DICOM est en cours d'exécution. Appuyez sur Ctrl+C pour quitter.")
    

     # Démarrez le serveur Flask
    print("Le serveur Flask est en cours de démarrage.")
    app.run(host=Config.API_HOST,
            port=Config.API_PORT,
            debug=Config.API_DEBUG,
            use_reloader=False)
    
   