# Ce module définit le Middleware Process Manager (MPM), qui orchestre le flux de données
# et applique les règles métier. Il sert de hub central pour la communication
# entre les différents composants du middleware (DICOM, HL7, Master Files, etc.).

import logging
import os
from pathlib import Path
from sqlalchemy.exc import IntegrityError
from typing import Dict, Any, List
from datetime import datetime

from core.services import (
    PatientService,
    StudyService,
    SeriesService,
    InstanceService,
)
from core.dicom.utils import get_dicom_element
from core.hl7.utils import validate_hl7_message
from core.dicom.parser import parse_dicom_to_thairis_payload, extract_dicom_metadata_for_storage
from core.hl7.sender import send_to_thairis
from core.dicom.sender import DicomSender
from core.hl7.parser import parse_hl7_to_generic_payload

# Configuration de la journalisation
logger = logging.getLogger(__name__)


def safe_get_str(ds, key):
    val = ds.get(key)
    if val is None:
        return ""
    if hasattr(val, "value"):
        val = val.value
    if isinstance(val, (bytes, bytearray)):
        return val.decode(errors="ignore")
    return str(val)


def parse_dicom_date(date_str):
    """Convertit une date DICOM (AAAAMMJJ) en objet date, ou None si vide/invalide."""
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y%m%d").date()
    except Exception:
        return None

def parse_hl7_date(hl7_date_str):
    """Convertit une date HL7 (YYYYMMDD) en objet date."""
    if not hl7_date_str or len(hl7_date_str) < 8:
        return None
    try:
        return datetime.strptime(hl7_date_str[:8], "%Y%m%d").date()
    except ValueError:
        return None

class MiddlewareProcessManager:
    """
    Le Middleware Process Manager (MPM) est responsable de l'orchestration du flux de données
    et de l'application des règles métier.
    """

    def __init__(self, db_session_factory):
        self.db_session_factory = db_session_factory
        self.patient_service = lambda: PatientService(db_session_factory())
        self.study_service = lambda: StudyService(db_session_factory())
        self.series_service = lambda: SeriesService(db_session_factory())
        self.instance_service = lambda: InstanceService(db_session_factory())
        self.dicom_sender = DicomSender()
        print("MPM: Initialisé avec une session de base de données et un DicomSender.")

    def process_dicom_event(self, event_type: str, dataset: Any, dicom_bytes: bytes = None) -> None:
        """Traite un événement DICOM entrant (C-STORE, C-FIND)."""
        session = self.db_session_factory()
        patient_service = PatientService(session)
        study_service = StudyService(session)
        series_service = SeriesService(session)
        instance_service = InstanceService(session)

        logger.info(f"Traitement de l'événement DICOM : {event_type}")

        try:
            if event_type == "C-STORE":
                self._process_c_store(dataset, dicom_bytes, patient_service, study_service, series_service, instance_service, session)
            elif event_type == "C-FIND":
                self._process_c_find(dataset, study_service)
            else:
                logger.warning(f"Type d'événement DICOM non pris en charge : {event_type}")

            session.commit()

            # Envoi vers ThaiRIS
            thairis_payload = parse_dicom_to_thairis_payload(dataset)
            if thairis_payload:
                success, response = send_to_thairis(
                    payload=thairis_payload,
                    mrn=thairis_payload.get("mrn", ""),
                    xray_codes=thairis_payload.get("ProcedureCodes", []),
                    referrer=thairis_payload.get("Referrer", ""),
                    department=thairis_payload.get("Department", ""),
                )
                if success:
                    logger.info("MPM: Examen envoyé avec succès à ThaiRIS.")
                else:
                    logger.warning("MPM: Échec de l'envoi de l'examen à ThaiRIS.")

        except Exception:
            session.rollback()
            logger.exception(f"Erreur lors du traitement de l'événement DICOM {event_type}")
            raise
        finally:
            session.close()

    def _process_c_store(self, dataset, dicom_bytes, patient_service, study_service, series_service, instance_service, session):
        """Traite une commande C-STORE en sauvegardant patient, study, series, instance."""
        logger.info("Traitement de C-STORE avec le nouveau modèle de métadonnées")

        try:
            metadata = extract_dicom_metadata_for_storage(dataset)
            if not metadata:
                logger.error("Aucune métadonnée extraite du dataset DICOM")
                return

            patient_data = metadata.get("patient", {})
            study_data = metadata.get("study", {})
            series_data = metadata.get("series", {})
            instance_data = metadata.get("instance", {})        

             # Debug: afficher les métadonnées extraites
            logger.debug(f"Patient data: {patient_data}")
            logger.debug(f"Study data: {study_data}")
            logger.debug(f"Series data: {series_data}")
            logger.debug(f"Instance data: {instance_data}")

            # Vérification des champs obligatoires
            required_fields = {
                "patient": ["patient_id", "patient_name"],
                "study": ["study_instance_uid"],
                "series": ["series_instance_uid", "modality"],
                "instance": ["sop_instance_uid"],
            }
            for level, fields in required_fields.items():
                for field in fields:
                    if not metadata[level].get(field):
                        slogger.error(f"Champ {level} requis manquant: {field}")
                        raise ValueError(f"Champ {level} requis manquant: {field}")

            # Gestion du patient
            logger.debug(f"Création patient avec: {patient_data}")
            
            patient = patient_service.get_patient_by_pacs_id(patient_data["patient_id"])
            if not patient:
                patient = patient_service.create_patient(
                    nom=str(patient_data["patient_name"]),
                    dob=parse_dicom_date(patient_data.get("patient_birth_date")),
                    sexe=patient_data.get("patient_sex"),
                    ris_patient_id=None,
                    pacs_patient_id=patient_data["patient_id"],
                )
                logger.info(f"Nouveau patient créé : {patient_data['patient_id']}")

            # Gestion de l'étude
            logger.debug(f"Création étude avec: {study_data}")
            study = study_service.get_study_by_uid(study_data["study_instance_uid"])
            if not study:
                study = study_service.create_study(
                    patient_id=patient.patient_id,
                    study_instance_uid=study_data["study_instance_uid"],
                    study_id=study_data.get("study_id"),
                    accession_number=study_data.get("accession_number"),
                    study_date=parse_dicom_date(study_data.get("study_date")),
                    study_description=study_data.get("study_description"),
                    referring_physician_name=study_data.get("referring_physician_name"),
                )
                logger.info(f"Nouvelle étude créée : {study_data['study_instance_uid']}")

            # Gestion de la série
            logger.debug(f"Création série avec: {series_data}")
            series = series_service.get_series_by_uid(series_data["series_instance_uid"])
            if not series:
                series = series_service.create_series(
                    study_id=study.id,
                    series_instance_uid=series_data["series_instance_uid"],
                    modality=series_data["modality"],
                    series_number=series_data.get("series_number"),
                    series_description=series_data.get("series_description"),
                    protocol_name=series_data.get("protocol_name"),
                    body_part_examined=series_data.get("body_part_examined"),
                    slice_thickness=series_data.get("slice_thickness"),
                )
                session.flush()
                logger.info(f"Nouvelle série créée : {series_data['series_instance_uid']}")
            
            if dicom_bytes is None:
                logger.error("Les données binaires DICOM (dicom_bytes) sont absentes lors de la sauvegarde du fichier.")
                raise ValueError("dicom_bytes ne doit pas être None pour la sauvegarde du fichier DICOM.")
            # Sauvegarde du fichier DICOM
            file_path = self._save_dicom_file(dicom_bytes, patient_data, study_data, series_data, instance_data)

            # Gestion de l'instance
            logger.debug(f"Création instance avec: {instance_data}")
            instance = instance_service.get_instance_by_uid(instance_data["sop_instance_uid"])
            if not instance:
                if not series or not getattr(series, "id", None):
                    logger.error("Impossible de créer l'instance : la série n'existe pas ou son id est None.")
                    raise ValueError("La série doit exister et avoir un id avant de créer une instance.")

                instance = instance_service.create_instance(
                    series_id=series.id,
                    sop_instance_uid=instance_data["sop_instance_uid"],
                    instance_number=instance_data.get("instance_number"),
                    file_path=file_path,
                    rows=instance_data.get("rows"),
                    columns=instance_data.get("columns"),
                    pixel_spacing=instance_data.get("pixel_spacing"),
                    image_position=instance_data.get("image_position"),
                    image_orientation=instance_data.get("image_orientation"),
                    slice_location=instance_data.get("slice_location"),
                    window_center=instance_data.get("window_center"),
                    window_width=instance_data.get("window_width"),
                    rescale_intercept=instance_data.get("rescale_intercept"),
                    rescale_slope=instance_data.get("rescale_slope"),
                    # photometric_interpretation=instance_data.get("photometric_interpretation"),
                )
                logger.info(f"Instance créée : {instance_data['sop_instance_uid']}")

        except Exception:
            session.rollback()
            logger.exception("Erreur lors du traitement C-STORE")
            raise

    def _save_dicom_file(self, dicom_bytes, patient_data, study_data, series_data, instance_data):
        """Sauvegarde le fichier DICOM sur le système de fichiers."""
        storage_root = os.getenv("DICOM_STORAGE_ROOT", "C:/dicom_storage")
        patient_id = patient_data["patient_id"]
        study_uid = study_data["study_instance_uid"]
        series_uid = series_data["series_instance_uid"]
        instance_uid = instance_data["sop_instance_uid"]

        destination_dir = Path(storage_root) / patient_id / study_uid / series_uid
        destination_dir.mkdir(parents=True, exist_ok=True)
        destination_path = destination_dir / f"{instance_uid}.dcm"

        with open(destination_path, "wb") as f:
            f.write(dicom_bytes)

        logger.info(f"Fichier DICOM sauvegardé : {destination_path}")
        return str(destination_path)

    def _process_c_find(self, dataset: Any, study_service) -> List[Dict[str, Any]]:
        """Traite une requête C-FIND."""
        logger.info("Traitement de C-FIND")

        patient_id_from_dicom = safe_get_str(dataset, "PatientID")
        study_instance_uid = safe_get_str(dataset, "StudyInstanceUID")
        series_instance_uid = safe_get_str(dataset, "SeriesInstanceUID")

        query_params = {}
        if patient_id:
            query_params["patient_id"] = patient_id
        if study_instance_uid:
            query_params["study_instance_uid"] = study_instance_uid
        if series_instance_uid:
            query_params["series_instance_uid"] = series_instance_uid

        studies = study_service.find_studies(**query_params)

        results = []
        for study in studies:
            results.append({
                "PatientID": study.patient_id,
                "StudyInstanceUID": study.study_instance_uid,
                "SeriesInstanceUID": study.series_instance_uid,
                "AccessionNumber": study.accession_number
            })
        logger.info(f"C-FIND a retourné {len(results)} résultats")
        return results


    def process_hl7_event(self, message: Any) -> None:
        """
        Traite un message HL7 entrant.

        Args:
            message: L'objet hl7.Message représentant le message HL7.
        """
        logger.info(f"Traitement du message HL7 : {message.message_type}")

        try:
            if message.message_type == 'ADT':
                self._process_adt_message(message)
            
        
            message_type = str(message['MSH'][9][0])
            
            if message_type == 'ORM^O01':
                print("MPM: Message de type ORM^O01 (commande d'examen) détecté.")
                # Le parser HL7 extrait les données dans un dictionnaire générique
                order_data =parse_hl7_to_generic_payload(message)
                
                if order_data:
                    # Ici, nous appelons le DicomSender pour informer le PACS
                    self.dicom_sender.send_order_to_pacs(order_data)
                
            elif message_type == 'ORU^R01':
                # Gérer un autre type de message, par exemple les rapports
                pass

            else:
                logger.warning(f"Type de message HL7 non pris en charge : {message.message_type}")
            # ... Ajoutez d'autres types de messages HL7 si nécessaire
              
        except Exception as e:
            logger.error(f"Erreur lors du traitement du message HL7 {message.message_type}: {e}")
            raise  # Relaisser l'exception

    def _process_adt_message(self, message: Any) -> None:
        """
        Traite un message HL7 ADT (Admission, Discharge, Transfer).

        Args:
            message: L'objet hl7.Message représentant le message ADT.
        """
        logger.info("Traitement du message ADT")

        # Exemple de logique : extraire les informations du patient du message ADT
        # et les enregistrer dans la base de données.
        try:
            # Extraction des données HL7 - correction des indices
            patient_id = str(message['PID'][3][0][1])  # PID.3.1 (Patient ID)
            patient_name = str(message['PID'][5][0][1])  # PID.5.1 (Nom de famille)
            patient_given_name = str(message['PID'][5][0][2]) if len(message['PID'][5][0]) > 2 else ""  # PID.5.2 (Prénom)
            patient_dob = str(message['PID'][7][0][1]) if message['PID'][7] else None  # PID.7.1 (Date de naissance)
            patient_sex = str(message['PID'][8][0][1]) if message['PID'][8] else None  # PID.8.1 (Sexe)

            if not patient_id:
                logger.error("Patient ID manquant dans le message ADT")
                return

            # Vérifier si le patient existe déjà
            session = self.db_session_factory()
            patient_service = PatientService(session)
            
            patient = patient_service.get_patient_by_pacs_id(patient_id)
            if not patient:
                # Créer un nouveau patient
                patient = patient_service.create_patient(
                    nom=f"{patient_name}^{patient_given_name}",  # Format DICOM standard
                    dob=parse_hl7_date(patient_dob) if patient_dob else None,
                    sexe=patient_sex,
                    ris_patient_id=None,
                    pacs_patient_id=patient_id
                )
                logger.info(f"Nouveau patient créé : {patient_id}")
            else:
                # Mettre à jour le patient existant
                patient.nom = f"{patient_name}^{patient_given_name}"
                if patient_dob:
                    patient.dob = parse_hl7_date(patient_dob)
                if patient_sex:
                    patient.sexe = patient_sex
                logger.info(f"Patient existant mis à jour : {patient_id}")

            session.commit()
            session.close()

            logger.info(f"Message ADT traité pour le patient {patient_id}")

        except Exception as e:
            logger.error(f"Erreur lors du traitement du message ADT: {e}")
            if 'session' in locals():
                session.rollback()
                session.close()
