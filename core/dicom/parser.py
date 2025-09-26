"""
Ce module fournit des fonctions pour analyser et générer des messages DICOM complexes.
"""

import io
import logging
import pydicom
from pydicom.dataset import Dataset
from typing import Any, List, Dict, Optional, Union
from pydicom.datadict import tag_for_keyword, dictionary_VR
from core.metadata.events import EventService
from database.database import SessionLocal

# Configuration du logger
logger = logging.getLogger(__name__)


def extract_dicom_metadata_for_storage(dataset: Any) -> Dict[str, Optional[Dict]]:
    """
    Extrait les métadonnées DICOM essentielles pour le stockage et l'indexation dans la base de données.
    Retourne un dictionnaire structuré avec les données pour chaque niveau de la hiérarchie DICOM.

    Args:
        dataset: Un dataset pydicom.

    Returns:
        Un dictionnaire avec les clés 'patient', 'study', 'series', 'instance'.
    """

    try:
        logger.info("Extraction des métadonnées DICOM...")
        logger.debug(f"Tags DICOM disponibles: {list(dataset.dir())}")

        # --------------------------------------------------------------------
        # PATIENT
        # --------------------------------------------------------------------
        patient_data = {
            "patient_id": getattr(dataset, "PatientID", None),
            "patient_name": getattr(dataset, "PatientName", None),
            "patient_birth_date": getattr(dataset, "PatientBirthDate", None),
            "patient_sex": getattr(dataset, "PatientSex", None),
        }

        # --------------------------------------------------------------------
        # STUDY
        # --------------------------------------------------------------------
        study_data = {
            "study_instance_uid": getattr(dataset, "StudyInstanceUID", None),
            "study_id": getattr(dataset, "StudyID", None),
            "accession_number": getattr(dataset, "AccessionNumber", None),
            "study_date": getattr(dataset, "StudyDate", None),
            "study_time": getattr(dataset, "StudyTime", None),
            "study_description": getattr(dataset, "StudyDescription", None),
            "referring_physician_name": getattr(dataset, "ReferringPhysicianName", None),
        }

        # --------------------------------------------------------------------
        # SERIES
        # --------------------------------------------------------------------
        series_data = {
            "series_instance_uid": getattr(dataset, "SeriesInstanceUID", None),
            "modality": getattr(dataset, "Modality", None),
            "series_number": getattr(dataset, "SeriesNumber", None),
            "series_description": getattr(dataset, "SeriesDescription", None),
            "protocol_name": getattr(dataset, "ProtocolName", None),
            "body_part_examined": getattr(dataset, "BodyPartExamined", None),
            "slice_thickness": getattr(dataset, "SliceThickness", None),
        }

        # --------------------------------------------------------------------
        # INSTANCE
        # --------------------------------------------------------------------
        instance_data = {
            "sop_instance_uid": getattr(dataset, "SOPInstanceUID", None),
            "instance_number": getattr(dataset, "InstanceNumber", None),
            "rows": getattr(dataset, "Rows", None),
            "columns": getattr(dataset, "Columns", None),
            "pixel_spacing": getattr(dataset, "PixelSpacing", None),
            "image_position": getattr(dataset, "ImagePositionPatient", None),
            "image_orientation": getattr(dataset, "ImageOrientationPatient", None),
            "slice_location": getattr(dataset, "SliceLocation", None),
            "window_center": getattr(dataset, "WindowCenter", None),
            "window_width": getattr(dataset, "WindowWidth", None),
            "rescale_intercept": getattr(dataset, "RescaleIntercept", None),
            "rescale_slope": getattr(dataset, "RescaleSlope", None),
            "photometric_interpretation": getattr(dataset, "PhotometricInterpretation", None),
            "bits_allocated": getattr(dataset, "BitsAllocated", None),
            "bits_stored": getattr(dataset, "BitsStored", None),
            "pixel_representation": getattr(dataset, "PixelRepresentation", None),
        }

        # --------------------------------------------------------------------
        # Nettoyage des champs multi-values
        # --------------------------------------------------------------------
        def normalize_value(value):
            if isinstance(value, (list, tuple)):
                return "\\".join(map(str, value))
            return str(value) if value is not None else None

        for key in ["pixel_spacing", "image_position", "image_orientation",
                    "window_center", "window_width"]:
            instance_data[key] = normalize_value(instance_data[key])

        return {
            "patient": patient_data,
            "study": study_data,
            "series": series_data,
            "instance": instance_data,
        }

    except Exception as e:
        logger.exception("Erreur lors de l'extraction des métadonnées DICOM")
        raise


def parse_dicom_to_thairis_payload(dataset: Any) -> dict | None:
    """
    Convertit un dataset DICOM en un payload pour l'API de ThaiRIS.
    """
    print("Parser DICOM: Début de la conversion du dataset...")

    db_session = SessionLocal()
    event_service = EventService(db_session)
    try:
        mrn = getattr(dataset, "PatientID", "")
        name = getattr(dataset, "PatientName", "")
        dob = getattr(dataset, "PatientBirthDate", "")
        height = getattr(dataset, "PatientSize", "")
        weight = getattr(dataset, "PatientWeight", "")
        accession_no = getattr(dataset, "AccessionNumber", "")
        study_desc = getattr(dataset, "StudyDescription", "")
        modality = getattr(dataset, "Modality", "")
        study_date = getattr(dataset, "StudyDate", "")
        study_time = getattr(dataset, "StudyTime", "")
        referring_physician = getattr(dataset, "ReferringPhysicianName", "")
        institution_name = getattr(dataset, "InstitutionName", "")

        # Mapping simplifié
        referrer_mapping = {"DEFAULT": "001"}
        department_mapping = {"DEFAULT": "1670944632"}
        procedure_mapping = {"DEFAULT": "C0110"}

        ref_phys_name = str(referring_physician).replace("^", " ").strip().upper()
        referrer_code = referrer_mapping.get(ref_phys_name, "001")
        department_code = department_mapping.get(institution_name.strip(), "1670944632")
        proc_code = procedure_mapping.get(study_desc.strip().upper(), "C0110")

        if "^" in str(name):
            lastname, firstname = str(name).split("^", 1)
        else:
            lastname, firstname = str(name), ""

        if height:
            try:
                height_cm = float(height) * 100 if float(height) < 3 else float(height)
            except Exception:
                height_cm = ""
        else:
            height_cm = ""

        thairis_payload = {
            "center": "CENTRAL",
            "mrn": str(mrn),
            "Name": firstname.strip(),
            "Lastname": lastname.strip(),
            "DOB": str(dob),
            "Height": str(height_cm),
            "Weight": str(weight),
            "ACCESSION_NO": str(accession_no),
            "STUDY_DESC": str(study_desc),
            "STUDY_DATE": str(study_date),
            "STUDY_TIME": str(study_time),
            "MODALITY": str(modality),
            "STATUS": "SCHEDULING",
            "ORDER_ID": str(accession_no),
            "REFERRING_PHYSICIAN": str(referring_physician),
            "SERVICE_TYPE": "OUTPATIENT",
            "Referrer": referrer_code,
            "Department": department_code,
            "Procedure": proc_code,
        }

        event_service.create_event(
            event_type="DICOM_PARSED",
            description="DICOM parsing réussi",
            handler="dicom_parser",
            metadata={"PatientID": getattr(dataset, "PatientID", None)},
        )

        print("Parser DICOM: Conversion réussie en payload ThaiRIS.")
        return thairis_payload

    except Exception as e:
        event_service.create_event(
            event_type="DICOM_PARSE_ERROR",
            description=str(e),
            handler="dicom_parser",
            metadata={},
        )
        logger.exception("Erreur lors de la conversion du dataset DICOM vers ThaiRIS")
        return None


def parse_dicom_message(data: bytes) -> Dataset:
    """
    Analyse un message DICOM brut (bytes) et retourne un Dataset pydicom.
    """
    try:
        return pydicom.dcmread(io.BytesIO(data), force=True)
    except Exception as e:
        raise Exception(f"Erreur lors de l'analyse du message DICOM : {e}")


def generate_c_find_request(
    study_instance_uid: Optional[str] = None,
    patient_id: Optional[str] = None,
    modalities_in_study: Optional[List[str]] = None,
    **kwargs: Dict[str, Any],
) -> Dataset:
    """
    Génère un Dataset pydicom pour une requête C-FIND.
    """
    query_dataset = Dataset()
    query_dataset.QueryRetrieveLevel = "STUDY"

    if study_instance_uid:
        query_dataset.StudyInstanceUID = study_instance_uid
    if patient_id:
        query_dataset.PatientID = patient_id
    if modalities_in_study:
        query_dataset.ModalitiesInStudy = modalities_in_study

    for key, value in kwargs.items():
        setattr(query_dataset, key, value)

    return query_dataset


def generate_dicom_dataset(elements: Dict[str, Union[str, int, List[Union[str, int]]]]) -> Dataset:
    """
    Génère un Dataset pydicom à partir d'un dictionnaire d'éléments DICOM.
    """
    dataset = Dataset()
    for element_name, value in elements.items():
        tag = tag_for_keyword(element_name)
        if not tag:
            raise ValueError(f"Nom d'élément DICOM non valide : {element_name}")

        vr = dictionary_VR(tag) or "LO"

        if isinstance(value, list):
            value = [str(v) for v in value]

        dataset.add_new(tag, vr, value)
    return dataset
