"""
Ce module fournit des fonctions utilitaires pour la gestion de HL7.
"""

import hl7
from typing import List, Dict, Optional, Union, Any
import logging
import datetime

# Configuration de la journalisation
logger = logging.getLogger(__name__)

def create_hl7_message(
    message_type: str,
    trigger_event: str,
    sending_application: str,
    sending_facility: str,
    receiving_application: str,
    receiving_facility: str,
    segments: List[str],
    fields: Dict[str, Any],
    version: str = "2.5.1"  # Ajout de la version HL7 par défaut
) -> str:
    """
    Crée une chaîne de message HL7 à partir des paramètres fournis.
    Gère une plus grande variété de types de données et inclut la validation.

    Args:
        message_type: Le type de message HL7 (par exemple, ADT).
        trigger_event: L'événement déclencheur (par exemple, A01).
        sending_application: L'application émettrice.
        sending_facility: L'établissement émetteur.
        receiving_application: L'application réceptrice.
        receiving_facility: L'établissement récepteur.
        segments: Les noms des segments HL7 dans l'ordre (par exemple, ['MSH', 'PID', 'PV1']).
        fields: Un dictionnaire contenant les données des champs de segment.
            Les clés sont les noms des segments (par exemple, 'PID-3' pour Patient ID).
            Les valeurs peuvent être des chaînes, des nombres, des dates/heures (datetime) ou des listes de ceux-ci.
        version: La version de HL7 à utiliser (par défaut : "2.5.1").

    Returns:
        Une chaîne représentant le message HL7.

    Raises:
        ValueError: Si des paramètres requis sont manquants ou non valides, ou si des types de données HL7 ne sont pas valides.
        TypeError: Si le type d'une valeur de champ n'est pas pris en charge.
    """
    now = datetime.datetime.now()
    timestamp = now.strftime("%Y%m%d%H%M%S")

    # Validation de base
    if not all([message_type, trigger_event, sending_application, sending_facility, receiving_application, receiving_facility, segments]):
        raise ValueError("Tous les paramètres requis (message_type, trigger_event, sending_application, sending_facility, receiving_application, receiving_facility, segments) doivent être fournis.")
    if not isinstance(segments, list):
        raise TypeError("Le paramètre 'segments' doit être une liste.")
    if not isinstance(fields, dict):
        raise TypeError("Le paramètre 'fields' doit être un dictionnaire.")

    # Créer un objet Message HL7
    msg = hl7.Message(message_type)
    msg.version = version

    # MSH Segment
    msg.fields[0][0] = 'MSH'
    msg.fields[0][1] = '^~\&'  # Field Separator, Encoding Characters
    msg.fields[0][3] = sending_application
    msg.fields[0][4] = sending_facility
    msg.fields[0][5] = receiving_application
    msg.fields[0][6] = receiving_facility
    msg.fields[0][7] = timestamp
    msg.fields[0][9] = f"{message_type}^{trigger_event}"
    msg.fields[0][10] = '1'  # Message Control ID
    msg.fields[0][12] = version # HL7 Version


    # Ajouter d'autres segments
    for segment_name in segments[1:]:  # Skip MSH
        msg.append(segment_name)

    # Populate the segments
    for field_name, value in fields.items():
        segment_name, field_position = field_name.split('-')
        segment_index = segments.index(segment_name)
        try:
            if isinstance(value, list):
                # Gérer les champs répétés
                for i, v in enumerate(value):
                    msg[segment_index][field_position][i+1] = _format_hl7_value(v)
            else:
                msg[segment_index][field_position] = _format_hl7_value(value)
        except IndexError as e:
            raise ValueError(f"Champ HL7 invalide '{field_name}': {e}")
        except TypeError as e:
            raise TypeError(f"Type de valeur HL7 non pris en charge pour le champ '{field_name}': {e}")

    return str(msg)



def _format_hl7_value(value: Any) -> str:
    """
    Formate une valeur en une chaîne HL7 appropriée.

    Args:
        value: La valeur à formater.  Peut être une chaîne, un nombre, un datetime ou None.

    Returns:
        Une représentation de chaîne de la valeur formatée pour HL7.

    Raises:
        TypeError: Si le type de la valeur n'est pas pris en charge.
    """
    if value is None:
        return ''
    elif isinstance(value, str):
        return value
    elif isinstance(value, (int, float)):
        return str(value)
    elif isinstance(value, datetime.datetime):
        return value.strftime("%Y%m%d%H%M%S.%f")  # YYYYMMDDHHMMSS.SSSS
    elif isinstance(value, datetime.date):
        return value.strftime("%Y%m%d")  # YYYYMMDD
    else:
        raise TypeError(f"Type de valeur HL7 non pris en charge : {type(value)}")



def validate_hl7_message(message_string: str) -> bool:
    """
    Valide si une chaîne est un message HL7 valide (vérification minimale).

    Args:
        message_string: La chaîne à valider.

    Returns:
        True si la chaîne semble être un message HL7 valide, False sinon.
    """
    if not isinstance(message_string, str):
        return False
    # Vérification minimale : la chaîne doit commencer par "MSH" et contenir des séparateurs de champs
    return message_string.startswith("MSH") and any(c in message_string for c in ['|', '^', '~'])