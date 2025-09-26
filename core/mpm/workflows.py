"""
Ce module définit les flux de travail pour le middleware MRIMS.
"""

from typing import Dict, Any, List, Optional
from core.services import PatientService, StudyService, SeriesService, InstanceService
from core.models import Patient, Study, Series, Instance
import logging
from datetime import datetime

# Configuration de la journalisation
logger = logging.getLogger(__name__)

class WorkflowManager:
    """
    Gère les flux de travail pour le middleware MRIMS.
    """

    def __init__(self, db_session):
        """
        Initialise le gestionnaire de flux de travail avec une session de base de données.

        Args:
            db_session: La session SQLAlchemy à utiliser.
        """
        self.db_session = db_session
        self.patient_service = PatientService(db_session)
        self.study_service = StudyService(db_session)
        self.series_service = SeriesService(db_session)
        self.instance_service = InstanceService(db_session)

    def create_patient_and_study(self, patient_data: Dict[str, Any], study_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Crée un patient et une étude associés dans un flux de travail transactionnel.

        Args:
            patient_data: Un dictionnaire contenant les données du patient.
            study_data: Un dictionnaire contenant les données de l'étude.

        Returns:
            Un dictionnaire contenant les données du patient et de l'étude créés, ou None en cas d'échec.
        """
        try:
            # Créer le patient
            patient = self.patient_service.create_patient(
                patient_id=patient_data['patient_id'],
                nom=patient_data['nom'],
                dob=patient_data.get('dob'),  # Utiliser get() pour les champs optionnels
                sexe=patient_data['sexe'],
                ris_patient_id=patient_data.get('ris_patient_id'),
                pacs_patient_id=patient_data.get('pacs_patient_id')
            )
            logger.info(f"Patient créé : {patient.patient_id}")

            # Créer l'étude
            study = self.study_service.create_study(
                patient_id=patient.patient_id,
                study_instance_uid=study_data['study_instance_uid'],
                study_id=study_data.get('study_id'),
                accession_number=study_data.get('accession_number'),
                study_date=study_data.get('study_date'),
                study_description=study_data.get('study_description'),
                referring_physician_name=study_data.get('referring_physician_name')
            )
            logger.info(f"Étude créée : {study.study_instance_uid} pour le patient {patient.patient_id}")

            # Retourner les données créées
            return {
                'patient': {
                    'patient_id': patient.patient_id,
                    'nom': patient.nom,
                    'dob': patient.dob,
                    'sexe': patient.sexe,
                    'ris_patient_id': patient.ris_patient_id,
                    'pacs_patient_id': patient.pacs_patient_id
                },
                'study': {
                    'study_id': study.id,
                    'study_instance_uid': study.study_instance_uid,
                    'study_id': study.study_id,
                    'accession_number': study.accession_number,
                    'study_date': study.study_date,
                    'study_description': study.study_description,
                    'referring_physician_name': study.referring_physician_name,
                    'patient_id': study.patient_id
                }
            }
        except Exception as e:
            logger.error(f"Erreur lors de la création du patient et de l'étude : {e}")
            self.db_session.rollback()
            return None

    def get_patient_studies(self, patient_id: str) -> Optional[Dict[str, Any]]:
        """
        Récupère un patient et ses études associées.

        Args:
            patient_id: L'ID du patient.

        Returns:
            Un dictionnaire contenant les données du patient et une liste de ses études,
            ou None si le patient n'est pas trouvé.
        """
        patient = self.patient_service.get_patient_by_pacs_id(patient_id)
        if not patient:
            logger.warning(f"Patient non trouvé : {patient_id}")
            return None

        studies = self.study_service.get_studies_by_patient_id(patient_id)
        study_list = []
        
        for study in studies:
            study_list.append({
                'study_id': study.id,
                'study_instance_uid': study.study_instance_uid,
                'study_id': study.study_id,
                'accession_number': study.accession_number,
                'study_date': study.study_date,
                'study_description': study.study_description,
                'referring_physician_name': study.referring_physician_name,
                'series_count': len(study.series) if study.series else 0
            })

        return {
            'patient': {
                'patient_id': patient.patient_id,
                'nom': patient.nom,
                'dob': patient.dob,
                'sexe': patient.sexe,
                'ris_patient_id': patient.ris_patient_id,
                'pacs_patient_id': patient.pacs_patient_id
            },
            'studies': study_list
        }

    def create_complete_dicom_workflow(self, 
                                     patient_data: Dict[str, Any],
                                     study_data: Dict[str, Any],
                                     series_data: Dict[str, Any],
                                     instance_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Crée un workflow complet Patient → Study → Series → Instance.
        
        Args:
            patient_data: Données du patient
            study_data: Données de l'étude
            series_data: Données de la série
            instance_data: Données de l'instance
            
        Returns:
            Dictionnaire avec toutes les entités créées ou None en cas d'erreur
        """
        try:
            # 1. Créer ou récupérer le patient
            patient = self.patient_service.get_patient_by_pacs_id(patient_data['patient_id'])
            if not patient:
                patient = self.patient_service.create_patient(**patient_data)
                logger.info(f"Patient créé : {patient.patient_id}")
            else:
                logger.info(f"Patient existant trouvé : {patient.patient_id}")

            # 2. Créer ou récupérer l'étude
            study = self.study_service.get_study_by_uid(study_data['study_instance_uid'])
            if not study:
                study_data['patient_id'] = patient.patient_id
                study = self.study_service.create_study(**study_data)
                logger.info(f"Étude créée : {study.study_instance_uid}")
            else:
                logger.info(f"Étude existante trouvée : {study.study_instance_uid}")

            # 3. Créer ou récupérer la série
            series = self.series_service.get_series_by_uid(series_data['series_instance_uid'])
            if not series:
                series_data['study_id'] = study.id
                series = self.series_service.create_series(**series_data)
                logger.info(f"Série créée : {series.series_instance_uid}")
            else:
                logger.info(f"Série existante trouvée : {series.series_instance_uid}")

            # 4. Créer l'instance (normalement nouvelle à chaque fois)
            instance_data['series_id'] = series.id
            instance = self.instance_service.create_instance(**instance_data)
            logger.info(f"Instance créée : {instance.sop_instance_uid}")

            self.db_session.commit()

            return {
                'patient': patient,
                'study': study,
                'series': series,
                'instance': instance
            }

        except Exception as e:
            logger.error(f"Erreur dans le workflow DICOM complet : {e}")
            self.db_session.rollback()
            return None

    def get_study_details(self, study_instance_uid: str) -> Optional[Dict[str, Any]]:
        """
        Récupère les détails complets d'une étude avec ses séries et instances.
        
        Args:
            study_instance_uid: UID de l'étude
            
        Returns:
            Dictionnaire avec les détails de l'étude ou None si non trouvée
        """
        study = self.study_service.get_study_by_uid(study_instance_uid)
        if not study:
            return None

        study_details = {
            'study': {
                'id': study.id,
                'study_instance_uid': study.study_instance_uid,
                'study_id': study.study_id,
                'accession_number': study.accession_number,
                'study_date': study.study_date,
                'study_description': study.study_description,
                'referring_physician_name': study.referring_physician_name,
                'patient_id': study.patient_id
            },
            'series': []
        }

        # Ajouter les séries avec leurs instances
        for series in study.series:
            series_data = {
                'id': series.id,
                'series_instance_uid': series.series_instance_uid,
                'modality': series.modality,
                'series_number': series.series_number,
                'series_description': series.series_description,
                'protocol_name': series.protocol_name,
                'instances': []
            }

            # Ajouter les instances de cette série
            for instance in series.instances:
                series_data['instances'].append({
                    'id': instance.id,
                    'sop_instance_uid': instance.sop_instance_uid,
                    'instance_number': instance.instance_number,
                    'file_path': instance.file_path,
                    'rows': instance.rows,
                    'columns': instance.columns
                })

            study_details['series'].append(series_data)

        return study_details

    def delete_study_cascade(self, study_instance_uid: str) -> bool:
        """
        Supprime une étude et toutes ses séries et instances associées.
        
        Args:
            study_instance_uid: UID de l'étude à supprimer
            
        Returns:
            True si suppression réussie, False sinon
        """
        try:
            study = self.study_service.get_study_by_uid(study_instance_uid)
            if not study:
                logger.warning(f"Étude non trouvée : {study_instance_uid}")
                return False

            # Supprimer toutes les instances et séries associées
            for series in study.series:
                for instance in series.instances:
                    self.instance_service.delete_instance(instance.sop_instance_uid)
                self.series_service.delete_series(series.series_instance_uid)

            # Supprimer l'étude
            self.study_service.delete_study(study_instance_uid)
            self.db_session.commit()
            
            logger.info(f"Étude {study_instance_uid} et données associées supprimées")
            return True

        except Exception as e:
            logger.error(f"Erreur lors de la suppression en cascade : {e}")
            self.db_session.rollback()
            return False

    def search_studies(self, **filters: Any) -> List[Dict[str, Any]]:
        """
        Recherche des études basée sur des critères multiples.
        
        Args:
            **filters: Critères de recherche (patient_id, study_date, modality, etc.)
            
        Returns:
            Liste des études correspondant aux critères
        """
        studies = self.study_service.find_studies(**filters)
        
        result = []
        for study in studies:
            result.append({
                'study_instance_uid': study.study_instance_uid,
                'study_id': study.study_id,
                'accession_number': study.accession_number,
                'study_date': study.study_date,
                'study_description': study.study_description,
                'patient_id': study.patient_id,
                'series_count': len(study.series),
                'modalities': list(set(series.modality for series in study.series if series.modality))
            })
        
        return result