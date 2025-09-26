"""
Ce module fournit des fonctions utilitaires générales pour l'application MRIMS.
"""

import logging
import os
from typing import Optional
import json
import datetime
from config import config  # Importez la configuration

# Configuration de la journalisation
logger = logging.getLogger(__name__)

def get_config(key: str, default: Optional[str] = None) -> Optional[str]:
    """
    Récupère une valeur de configuration à partir de la configuration de l'application.

    Args:
        key: La clé de la valeur de configuration à récupérer.
        default: Une valeur par défaut à retourner si la clé n'est pas trouvée.

    Returns:
        La valeur de configuration, ou la valeur par défaut si la clé n'est pas trouvée.
        Retourne None si la clé n'est pas trouvée et aucune valeur par défaut n'est fournie.
    """
    try:
        # Accèdez à la configuration via l'objet config importé.
        value = config.get(key, default)
        return value
    except AttributeError:
        logger.warning(f"Clé de configuration non trouvée : {key}. Retourne la valeur par défaut : {default}")
        return default
    except Exception as e:
        logger.error(f"Erreur lors de la récupération de la configuration pour la clé {key}: {e}")
        return default  # Retourne la valeur par défaut en cas d'erreur

def get_root_dir() -> str:
    """
    Récupère le répertoire racine du projet.

    Returns:
        Le chemin absolu du répertoire racine du projet.
    """
    # os.path.dirname(__file__) donne le répertoire du fichier actuel (utils.py)
    # os.path.dirname(os.path.dirname(...)) remonte de deux niveaux pour atteindre le répertoire racine
    return os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '..'))



def load_json_config(filename: str) -> Optional[dict]:
    """
    Charge la configuration à partir d'un fichier JSON.

    Args:
        filename: Le nom du fichier JSON (sans le chemin).  Le fichier doit se trouver
                  dans le répertoire 'config' du projet.

    Returns:
        Un dictionnaire contenant la configuration chargée, ou None en cas d'erreur.
    """
    root_dir = get_root_dir()
    config_file_path = os.path.join(root_dir, 'config', filename)
    try:
        with open(config_file_path, 'r') as f:
            config_data = json.load(f)
        return config_data
    except FileNotFoundError:
        logger.error(f"Fichier de configuration JSON non trouvé : {config_file_path}")
        return None
    except json.JSONDecodeError as e:
        logger.error(f"Erreur de décodage JSON dans {config_file_path}: {e}")
        return None
    except Exception as e:
        logger.error(f"Erreur inattendue lors du chargement de la configuration à partir de {config_file_path}: {e}")
        return None



def format_datetime(dt: datetime.datetime, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Formate un objet datetime en une chaîne avec le format spécifié.

    Args:
        dt: L'objet datetime à formater.
        format_str: La chaîne de format à utiliser (par défaut : "%Y-%m-%d %H:%M:%S").
                    Consultez la documentation de strftime pour les codes de formatage.

    Returns:
        Une représentation sous forme de chaîne de l'objet datetime.
        Retourne une chaîne vide si dt est None.
    """
    if dt is None:
        return ""
    try:
        return dt.strftime(format_str)
    except TypeError as e:
        logger.error(f"Erreur de type lors du formatage de la date/heure : {e}.  dt doit être un objet datetime.datetime.")
        return ""
    except ValueError as e:
        logger.error(f"Erreur de valeur lors du formatage de la date/heure avec le format '{format_str}': {e}")
        return ""
    except Exception as e:
        logger.error(f"Erreur inattendue lors du formatage de la date/heure : {e}")
        return ""
