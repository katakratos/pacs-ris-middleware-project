"""
Ce module gère l'envoi de messages HL7 aux systèmes externes.
"""

import requests
import logging
from typing import Optional, Tuple,List


from config import default
from core.metadata.events import EventService
from database.database import SessionLocal

# Configuration de la journalisation
logger = logging.getLogger(__name__)

THAIRIS_LOGIN_URL = default.THAIRIS_LOGIN_URL
THAIRIS_ORDER_URL = default.THAIRIS_ORDER_URL
userlogin = default.THAIRIS_USERNAME
userpassword = default.THAIRIS_PASSWORD


logging.basicConfig(level=logging.INFO)


# Session globale pour ThaiRIS
session: Optional[requests.Session] = None

def login_thairis() -> bool:
    """Connexion à ThaiRIS et récupération de PHPSESSID"""
    global session
    session = requests.Session()
    login_data = {
        'userlogin': userlogin,
        'password': userpassword,
    }

    try:
        response = session.post(
            THAIRIS_LOGIN_URL,
            data=login_data,
            allow_redirects=True,
            timeout=30,
            verify=False
        )
        if "login.html" in response.url.lower():
            logger.error("Échec de connexion ThaiRIS : login refusé")
            return False
        if "PHPSESSID" in session.cookies.get_dict():
            logger.info("Connexion réussie, PHPSESSID récupéré")
            return True
        else:
            logger.error("PHPSESSID manquant après connexion")
            return False
    except Exception as e:
        logger.error(f"Erreur lors de la connexion à ThaiRIS : {e}")
        return False


def add_exam_to_cart(mrn: str, xray_code: str) -> bool:
    """Ajoute un examen au panier"""
    global session
    if not session:
        logger.error("Session ThaiRIS non initialisée")
        return False

    params = {
        "HN": mrn,
        "XRAY_CODE": xray_code
    }

    try:
        response = session.get(THAIRIS_ORDER_URL, params=params, timeout=30, verify=False)
        if response.status_code == 200:
            logger.info(f"Examen {xray_code} ajouté au panier pour MRN {mrn}")
            return True
        else:
            logger.error(f"Erreur ajout panier {xray_code} : {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"Erreur réseau lors de l'ajout au panier : {e}")
        return False


def create_order(mrn: str, referrer: str, department: str) -> bool:
    """Crée l'ordre à partir des examens dans le panier"""
    global session
    if not session:
        logger.error("Session ThaiRIS non initialisée")
        return False

    params = {
        "TYPE": "INSERTNEW",
        "HN": mrn,
        "REFERRER": referrer,
        "DEPARTMENT": department
    }

    try:
        response = session.get(THAIRIS_ORDER_URL, params=params, timeout=30, verify=False)
        if response.status_code == 200:
            logger.info(f"Ordre créé pour MRN {mrn}")
            return True
        else:
            logger.error(f"Erreur création ordre : {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"Erreur réseau lors de la création de l'ordre : {e}")
        return False


def send_to_thairis(payload: dict, mrn: str, xray_codes: List[str], referrer: str, department: str, study_uid: Optional[str] = None) -> Tuple[bool, str]:
    """Fonction principale pour envoyer un ou plusieurs examens"""
    if not login_thairis():
        return False, "Échec login ThaiRIS"

    for code in xray_codes:
        params = {
            "HN": mrn,
            "XRAY_CODE": code
        }
        if study_uid:
            params["STUDY_UID"] = study_uid
        if not add_exam_to_cart(mrn, code):
            logger.error(f"Échec ajout examen {code}, arrêt du processus")
            return False, f"Échec ajout examen {code}"
    
     # Création de l'ordre
    order_params = {
        "TYPE": "INSERTNEW",
        "HN": mrn,
        "REFERRER": referrer,
        "DEPARTMENT": department
    }
    if study_uid:
        order_params["STUDY_UID"] = study_uid  # Si ThaiRIS le supporte

    response = session.get(THAIRIS_ORDER_URL, params=order_params, timeout=30, verify=False)
    logger.info(f"Réponse ThaiRIS: {response.text}")
    if create_order(mrn, referrer, department):
        return True, "Ordre créé avec succès"
    else:
        return False, "Échec création ordre"
