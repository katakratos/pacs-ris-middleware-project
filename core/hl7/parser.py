"""
Ce module fournit des fonctions pour analyser et générer des messages HL7 complexes.
"""

import hl7
from typing import List, Dict, Optional, Union, Any

def parse_hl7_to_generic_payload(hl7_message: Any) -> dict | None:
    print("Parser HL7: Début de la conversion du message...")
    try:
        message_type = hl7_message['MSH'][9][0] if 'MSH' in hl7_message else None
        if str(message_type) != 'ORM^O01':
            print(f"Parser HL7: Le type de message HL7 '{message_type}' n'est pas supporté.")
            return None

        # Extraction sécurisée
        mrn = hl7_message['PID'][3][0][0] if 'PID' in hl7_message and len(hl7_message['PID'][3]) > 0 else ''
        patient_name = ''
        if 'PID' in hl7_message and len(hl7_message['PID'][5][0]) >= 2:
            patient_name = hl7_message['PID'][5][0][0] + '^' + hl7_message['PID'][5][0][1]
        accession_no = hl7_message['ORC'][2][0] if 'ORC' in hl7_message and len(hl7_message['ORC'][2]) > 0 else ''
        study_date = hl7_message['OBR'][6][0][0] if 'OBR' in hl7_message and len(hl7_message['OBR'][6]) > 0 else ''
        # Ajout des nouveaux champs
        exam_code = hl7_message['OBR'][4][0][0] if 'OBR' in hl7_message and len(hl7_message['OBR'][4]) > 0 and len(hl7_message['OBR'][4][0]) > 0 else ''
        exam_desc = hl7_message['OBR'][4][0][1] if 'OBR' in hl7_message and len(hl7_message['OBR'][4]) > 0 and len(hl7_message['OBR'][4][0]) > 1 else ''
        modality = hl7_message['OBR'][24][0] if 'OBR' in hl7_message and len(hl7_message['OBR']) > 24 and len(hl7_message['OBR'][24]) > 0 else ''

        generic_payload = {
            "patient_id": str(mrn),
            "patient_name": str(patient_name),
            "accession_no": str(accession_no),
            "study_date": str(study_date),
            "exam_code": str(exam_code),
            "exam_desc": str(exam_desc),
            "modality": str(modality),
        }
        print("Parser HL7: Conversion réussie en payload générique.")
        return generic_payload

    except Exception as e:
        print(f"Parser HL7: Erreur lors de l'analyse du message HL7: {e}")
        return None

def parse_hl7_message(message_string: str) -> hl7.Message:
    """
    Analyse une chaîne de message HL7 et retourne un objet hl7.Message.

    Args:
        message_string: La chaîne de message HL7 à analyser.

    Returns:
        Un objet hl7.Message représentant le message HL7.

    Raises:
        hl7.exceptions.HL7Error: Si une erreur se produit lors de l'analyse du HL7.
    """
    try:
        return hl7.parse(message_string)
    except hl7.exceptions.HL7Error as e:
        raise Exception(f"Erreur lors de l'analyse du message HL7 : {e}")



def create_hl7_message(
    message_type: str,
    trigger_event: str,
    sending_application: str,
    sending_facility: str,
    receiving_application: str,
    receiving_facility: str,
    segments: List[str],
    fields: Dict[str, Any]
) -> str:
    """
    Crée une chaîne de message HL7 à partir des paramètres fournis.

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
            Les valeurs peuvent être des chaînes, des nombres, des dates ou des listes de ceux-ci.

    Returns:
        Une chaîne représentant le message HL7.

    Raises:
        ValueError: Si des paramètres requis sont manquants ou non valides.
    """
    import datetime
    now = datetime.datetime.now()
    timestamp = now.strftime("%Y%m%d%H%M%S")

    # Créer un objet Message HL7
    msg = hl7.Message(message_type)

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

    # Ajouter d'autres segments
    for segment_name in segments[1:]:  # Skip MSH
        msg.append(segment_name)

    # Populate the segments
    for field_name, value in fields.items():
        segment_name, field_position = field_name.split('-')
        segment_index = segments.index(segment_name)
        if isinstance(value, list):
            # Gérer les champs répétés
            for i, v in enumerate(value):
                msg[segment_index][field_position][i+1] = str(v)
        else:
            msg[segment_index][field_position] = str(value)

    return str(msg)