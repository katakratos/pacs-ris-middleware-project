"""
Ce module définit les services métier pour l'application MRIMS.
"""

import uuid
from sqlalchemy.orm import Session
from core.models import Patient, Location, Study, Series, Instance  # Importez vos modèles
from typing import Any, List, Optional,Dict
from datetime import datetime
import logging
from uuid import uuid4


# Configuration de la journalisation
logger = logging.getLogger(__name__)



class PatientService:
    """
    Fournit des services pour gérer les patients.
    """

    def __init__(self, session: Session):
        """
        Initialise le service avec une session de base de données.

        Args:
            session: La session SQLAlchemy à utiliser.
        """
        self.session = session

    def get_patient_by_id(self, patient_id: str) -> Optional[Patient]:
        """
        Récupère un patient par son ID.

        Args:
            patient_id: L'ID du patient à récupérer.

        Returns:
            Le patient s'il est trouvé, sinon None.
        """
        try:
            return self.session.query(Patient).filter(Patient.patient_id == patient_id).first()
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du patient {patient_id}: {e}")
            raise  # Relancez l'exception pour permettre une gestion plus poussée

    def get_all_patients(self) -> List[Patient]:
        """
        Récupère tous les patients.

        Returns:
            Une liste de tous les patients.
        """
        try:
            return self.session.query(Patient).all()
        except Exception as e:
            logger.error(f"Erreur lors de la récupération de tous les patients : {e}")
            print(f"Erreur lors de la récupération de tous les patients : {e}")  # Ajoute ce print
            raise

    def get_patient_by_pacs_id(self, pacs_patient_id: str) -> Optional[Patient]:
        """Récupère un patient par son identifiant PACS."""
        try:
            # C'est la ligne la plus importante pour la déduplication
            patient = self.session.query(Patient).filter(Patient.pacs_patient_id == pacs_patient_id).first()
            if patient:
                logger.info(f"Patient trouvé dans la base de données avec l'ID PACS: {pacs_patient_id}")
            else:
                logger.info(f"Patient non trouvé avec l'ID PACS: {pacs_patient_id}")
            return patient
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du patient PACS {pacs_patient_id}: {e}")
            # La ligne 'raise' est cruciale pour ne pas masquer les erreurs
            raise


    def create_patient(self,  nom: str, dob: datetime, sexe: str,
                   ris_patient_id: Optional[str] = None,
                   pacs_patient_id: Optional[str] = None) -> Patient:
        """
        Crée un nouveau patient.

        Args:
            nom: Le nom du patient.
            dob: La date de naissance du patient.
            sexe: Le sexe du patient.
            ris_patient_id: L'ID du patient dans le système RIS (facultatif).
            pacs_patient_id: L'ID du patient dans le système PACS (facult

        Returns:
            Le patient nouvellement créé.

        Raises:
            ValueError: Si un patient avec l'ID donné existe déjà.
            Exception: Pour toute autre erreur de base de données.
        """
        try:
            
            patient_id = str(uuid.uuid4())
            
            nouveau_patient = Patient(
                patient_id=patient_id,
                nom=nom,
                dob=dob,
                sexe=sexe,
                pacs_patient_id=pacs_patient_id,
                ris_patient_id=ris_patient_id
                
            )
            self.session.add(nouveau_patient)
            self.session.flush()
            # Refresh explicitement l'objet si nécessaire

            logger.info(f"Patient créé avec l'ID auto-généré  : {patient_id}")
            return nouveau_patient
        
        except ValueError as ve:
             raise ve # Relancez l'exception ValueError
        except Exception as e:
            logger.error(f"Erreur lors de la création du patient : {e}")
            self.session.rollback()  # Annulez la transaction en cas d'erreur
            raise  # Relancez l'exception pour permettre une gestion plus poussée

    def update_patient(self, patient_id: str, nom: Optional[str] = None, dob: Optional[datetime] = None,
                       sexe: Optional[str] = None) -> Optional[Patient]:
        """
        Met à jour les informations d'un patient existant.

        Args:
            patient_id: L'ID du patient à mettre à jour.
            nom: Le nouveau nom du patient (facultatif).
            dob: La nouvelle date de naissance du patient (facultatif).
            sexe: Le nouveau sexe du patient (facultatif).

        Returns:
            Le patient mis à jour s'il est trouvé, sinon None.
        """
        try:
            patient = self.get_patient_by_id(patient_id)
            if patient:
                if nom is not None:
                    patient.nom = nom
                if dob is not None:
                    patient.dob = dob
                if sexe is not None:
                    patient.sexe = sexe
                self.session.commit()
                logger.info(f"Patient mis à jour : {patient_id}")
                return patient
            else:
                logger.warning(f"Patient non trouvé pour la mise à jour : {patient_id}")
                return None
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour du patient {patient_id}: {e}")
            self.session.rollback()
            raise

    def get_patient_by_ris_id(self, ris_patient_id: str) -> Optional[Patient]:
        try:
            return self.session.query(Patient).filter(Patient.ris_patient_id == ris_patient_id).first()
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du patient RIS {ris_patient_id}: {e}")
            raise

   

    def delete_patient(self, patient_id: str) -> bool:
        """
        Supprime un patient par son ID.

        Args:
            patient_id: L'ID du patient à supprimer.

        Returns:
            True si le patient est supprimé, False sinon.
        """
        try:
            patient = self.get_patient_by_id(patient_id)
            if patient:
                self.session.delete(patient)
                self.session.flush()
                logger.info(f"Patient supprimé : {patient_id}")
                return True
            else:
                logger.warning(f"Patient non trouvé pour suppression : {patient_id}")
                return False
        except Exception as e:
            logger.error(f"Erreur lors de la suppression du patient {patient_id}: {e}")
            self.session.rollback()
            raise



# class ExamService:
#     """
#     Fournit des services pour gérer les examens.
#     """

#     def __init__(self, session: Session):
#         """
#         Initialise le service avec une session de base de données.

#         Args:
#             session: La session SQLAlchemy à utiliser.
#         """
#         self.session = session

    # def get_exam_by_id(self, exam_id: int) -> Optional[Exam]:
    #     """
    #     Récupère un examen par son ID.

    #     Args:
    #         exam_id: L'ID de l'examen à récupérer.

    #     Returns:
    #         L'examen s'il est trouvé, sinon None.
    #     """
    #     try:
    #         return self.session.query(Exam).filter(Exam.exam_id == exam_id).first()
    #     except Exception as e:
    #         logger.error(f"Erreur lors de la récupération de l'examen {exam_id} : {e}")
    #         raise
    
    # def get_exam_by_study_instance_uid(self, study_instance_uid: str):
    #     """
    #     Récupère un examen par son StudyInstanceUID.
    #     """
    #     try:
    #         return self.session.query(Exam).filter(Exam.exam_code == study_instance_uid).first()
    #     except Exception as e:
    #         logger.error(f"Erreur lors de la récupération de l'examen avec StudyInstanceUID {study_instance_uid}: {e}")
    #         raise


    # def get_all_exams(self) -> List[Exam]:
    #     """
    #     Récupère tous les examens.

    #     Returns:
    #         Une liste de tous les examens.
    #     """
    #     try:
    #         return self.session.query(Exam).all()
    #     except Exception as e:
    #         logger.error(f"Erreur lors de la récupération de tous les examens : {e}")
    #         raise

    # def create_exam(self, patient_id: str, exam_code: str, date: datetime,
    #                 study_instance_uid: str,
    #                 series_instance_uid: str,
    #                 ris_exam_code: Optional[str] = None,
    #                 pacs_exam_code: Optional[str] = None
    #                 ) -> Exam:
    #         """
    #         Crée un nouvel examen.

    #         Args:
    #             patient_id: L'ID du patient associé à l'examen.
    #             exam_code: Le code de l'examen.
    #             date: La date de l'examen.

    #         Returns:
    #             L'examen nouvellement créé.
    #         """
    #         try:
    #             nouveau_examen = Exam(
    #                 patient_id=patient_id,
    #                 exam_code=exam_code,
    #                 date=date,
    #                 ris_exam_code=ris_exam_code,
    #                 pacs_exam_code=pacs_exam_code,
    #                 study_instance_uid=study_instance_uid,
    #                 series_instance_uid=series_instance_uid
    #             )
    #             self.session.add(nouveau_examen)
    #             self.session.flush()
    #             logger.info(f"Examen créé : {nouveau_examen.exam_id}")
    #             return nouveau_examen
    #         except Exception as e:
    #             logger.error(f"Erreur lors de la création de l'examen pour le patient {patient_id}: {e}")
    #             self.session.rollback()
    #             raise

    # def get_exam_by_ris_code(self, ris_exam_code: str) -> Optional[Exam]:
    #     try:
    #         return self.session.query(Exam).filter(Exam.ris_exam_code == ris_exam_code).first()
    #     except Exception as e:
    #         logger.error(f"Erreur lors de la récupération de l'examen RIS {ris_exam_code}: {e}")
    #         raise

    # def get_exam_by_pacs_code(self, pacs_exam_code: str) -> Optional[Exam]:
    #     try:
    #         return self.session.query(Exam).filter(Exam.pacs_exam_code == pacs_exam_code).first()
    #     except Exception as e:
    #         logger.error(f"Erreur lors de la récupération de l'examen PACS {pacs_exam_code}: {e}")
    #         raise
    
    # def get_exam_by_study_and_series(self, study_instance_uid: str, series_instance_uid: str):
    #     return (
    #         self.session.query(Exam)
    #         .filter_by(study_instance_uid=study_instance_uid, series_instance_uid=series_instance_uid)
    #         .first()
    #     )

    # def update_exam(self, exam_id: int, patient_id: Optional[str] = None,
    #                 exam_code: Optional[str] = None, date: Optional[datetime] = None) -> Optional[Exam]:
    #     """
    #     Met à jour les informations d'un examen existant.

    #     Args:
    #         exam_id: L'ID de l'examen à mettre à jour.
    #         patient_id: Le nouvel ID du patient (facultatif).
    #         exam_code: Le nouveau code de l'examen (facultatif).
    #         date: La nouvelle date de l'examen (facultatif).

    #     Returns:
    #         L'examen mis à jour s'il est trouvé, sinon None.
    #     """
    #     try:
    #         examen = self.get_exam_by_id(exam_id)
    #         if examen:
    #             if patient_id is not None:
    #                 examen.patient_id = patient_id
    #             if exam_code is not None:
    #                 examen.exam_code = exam_code
    #             if date is not None:
    #                 examen.date = date
    #             self.session.flush()
    #             logger.info(f"Examen mis à jour : {exam_id}")
    #             return examen
    #         else:
    #             logger.warning(f"Examen non trouvé pour la mise à jour : {exam_id}")
    #             return None
    #     except Exception as e:
    #         logger.error(f"Erreur lors de la mise à jour de l'examen {exam_id} : {e}")
    #         self.session.rollback()
    #         raise

    # def delete_exam(self, exam_id: int) -> bool:
    #     """
    #     Supprime un examen par son ID.

    #     Args:
    #         exam_id: L'ID de l'examen à supprimer.

    #     Returns:
    #         True si l'examen est supprimé, False sinon.
    #     """
    #     try:
    #         examen = self.get_exam_by_id(exam_id)
    #         if examen:
    #             self.session.delete(examen)
    #             self.session.flush()
    #             logger.info(f"Examen supprimé : {exam_id}")
    #             return True
    #         else:
    #             logger.warning(f"Examen non trouvé pour suppression : {exam_id}")
    #             return False
    #     except Exception as e:
    #         logger.error(f"Erreur lors de la suppression de l'examen {exam_id} : {e}")
    #         self.session.rollback()
    #         raise
    
    # def get_exams_by_patient_id(self, patient_id: str) -> List[Exam]:
    #     """
    #     Récupère tous les examens pour un ID de patient donné.

    #     Args:
    #         patient_id: L'ID du patient pour lequel récupérer les examens.

    #     Returns:
    #         Une liste des examens du patient.
    #     """
    #     try:
    #         return self.session.query(Exam).filter(Exam.patient_id == patient_id).all()
    #     except Exception as e:
    #         logger.error(f"Erreur lors de la récupération des examens pour le patient {patient_id}: {e}")
    #         raise  # Relancez l'exception pour permettre une gestion plus poussée
            
    # def find_exams(self, **kwargs: Any) -> List[Exam]:
    #     """
    #     Recherche des examens en fonction de critères variables.

    #     Args:
    #         **kwargs:  Des arguments de mots-clés représentant les critères de recherche.
    #                    Par exemple, patient_id='123', exam_code='XRAY-001'.

    #     Returns:
    #         Une liste des examens qui correspondent aux critères.
    #     """
    #     try:
    #         query = self.session.query(Exam)
    #         for key, value in kwargs.items():
    #             if hasattr(Exam, key):  # Vérifie si l'attribut existe sur le modèle Exam
    #                 query = query.filter(getattr(Exam, key) == value)
    #             else:
    #                 logger.warning(f"Critère de recherche invalide : {key}")
    #                 # Vous pourriez choisir de lever une exception ici au lieu de simplement consigner un avertissement
    #         return query.all()
    #     except Exception as e:
    #         logger.error(f"Erreur lors de la recherche d'examens : {e}")
    #         raise


    # study_service.py
class StudyService:
    def __init__(self, session):
        self.session = session
    
    def get_all_studies(self) -> List[Study]:
        """Retourne toutes les études"""
        return self.session.query(Study).all()
    
    def get_study_by_uid(self, study_instance_uid: str) -> Optional[Study]:
        """Trouve une étude par son UID. Retourne None si non trouvée."""
        return self.session.query(Study).filter(Study.study_instance_uid == study_instance_uid).first()
    
    def create_study(self, **kwargs: Any) -> Study:
        """Crée une nouvelle étude avec les paramètres donnés"""
         # Conversion explicite des champs DICOM non natifs
        if "referring_physician_name" in kwargs and kwargs["referring_physician_name"] is not None:
            kwargs["referring_physician_name"] = str(kwargs["referring_physician_name"])
        if "study_description" in kwargs and kwargs["study_description"] is not None:
            kwargs["study_description"] = str(kwargs["study_description"])
        study = Study(**kwargs)
        self.session.add(study)
        self.session.commit()
        return study
    
    def update_study(self, study_uid: str, **kwargs: Any) -> Optional[Study]:
        """Met à jour une étude existante. Retourne None si non trouvée."""
        study = self.get_study_by_uid(study_uid)
        if study:
            for key, value in kwargs.items():
                if value is not None:
                    setattr(study, key, value)
            return study
        return None
    
    def delete_study(self, study_uid: str) -> bool:
        """Supprime une étude. Retourne True si supprimée, False si non trouvée."""
        study = self.get_study_by_uid(study_uid)
        if study:
            self.session.delete(study)
            return True
        return False
    
    def get_studies_by_patient_id(self, patient_id: str) -> List[Study]:
        """Retourne toutes les études d'un patient"""
        return self.session.query(Study).filter(Study.patient_id == patient_id).all()
    
    def find_studies(self, **kwargs: Any) -> List[Study]:
        """Recherche des études basée sur des critères"""
        query = self.session.query(Study)
        for key, value in kwargs.items():
            if value:
                query = query.filter(getattr(Study, key) == value)
        return query.all()

# series_service.py et instance_service.py similaires

class SeriesService:
    def __init__(self, session: Session) -> None:
        """Initialise le service avec une session de base de données."""
        self.session = session

    def get_all_series(self) -> List[Series]:
        """Retourne toutes les séries.
        
        Returns:
            List[Series]: Liste de toutes les séries dans la base de données
        """
        return self.session.query(Series).all()

    def get_series_by_uid(self, series_instance_uid: str) -> Optional[Series]:
        """Trouve une série par son UID unique.
        
        Args:
            series_instance_uid (str): L'UID unique de la série DICOM
            
        Returns:
            Optional[Series]: La série trouvée ou None si non trouvée
        """
        return self.session.query(Series).filter(
            Series.series_instance_uid == series_instance_uid
        ).first()

    def create_series(self, **kwargs: Any) -> Series:
        """Crée une nouvelle série avec les attributs spécifiés.
        
        Args:
            **kwargs: Attributs de la série (study_id, modality, series_instance_uid, etc.)
            
        Returns:
            Series: La série nouvellement créée
            
        Raises:
            ValueError: Si les attributs requis sont manquants
        """
        # Validation optionnelle des champs requis
        required_fields = ['study_id', 'series_instance_uid', 'modality']
        for field in required_fields:
            if field not in kwargs:
                raise ValueError(f"Le champ requis '{field}' est manquant")
        
        series = Series(**kwargs)
        self.session.add(series)
        return series

    def update_series(self, series_uid: str, **kwargs: Any) -> Optional[Series]:
        """Met à jour une série existante.
        
        Args:
            series_uid (str): UID de la série à mettre à jour
            **kwargs: Attributs à mettre à jour
            
        Returns:
            Optional[Series]: La série mise à jour ou None si non trouvée
        """
        series = self.get_series_by_uid(series_uid)
        if series:
            for key, value in kwargs.items():
                if value is not None:
                    setattr(series, key, value)
            return series
        return None

    def delete_series(self, series_uid: str) -> bool:
        """Supprime une série de la base de données.
        
        Args:
            series_uid (str): UID de la série à supprimer
            
        Returns:
            bool: True si la série a été supprimée, False si non trouvée
        """
        series = self.get_series_by_uid(series_uid)
        if series:
            self.session.delete(series)
            return True
        return False

    def get_series_by_study_id(self, study_id: int) -> List[Series]:
        """Retourne toutes les séries d'une étude spécifique.
        
        Args:
            study_id (int): ID de l'étude parente
            
        Returns:
            List[Series]: Liste des séries de l'étude
        """
        return self.session.query(Series).filter(Series.study_id == study_id).all()

    def get_series_by_study_uid(self, study_instance_uid: str) -> List[Series]:
        """Retourne toutes les séries d'une étude spécifique par son UID.
        
        Args:
            study_instance_uid (str): UID de l'étude parente
            
        Returns:
            List[Series]: Liste des séries de l'étude
        """
        return self.session.query(Series).join(Series.study).filter(
            Study.study_instance_uid == study_instance_uid
        ).all()

    def find_series(self, **kwargs: Any) -> List[Series]:
        """Recherche des séries basée sur des critères multiples.
        
        Args:
            **kwargs: Critères de recherche (modality, series_number, etc.)
            
        Returns:
            List[Series]: Liste des séries correspondant aux critères
        """
        query = self.session.query(Series)
        for key, value in kwargs.items():
            if value is not None:
                query = query.filter(getattr(Series, key) == value)
        return query.all()

    def get_series_with_instances_count(self, series_uid: str) -> Optional[Dict[str, Any]]:
        """Retourne une série avec le compte de ses instances.
        
        Args:
            series_uid (str): UID de la série
            
        Returns:
            Optional[Dict]: Dictionnaire avec la série et le compte d'instances, 
                           ou None si non trouvée
        """
        from sqlalchemy import func
        from core.models import Instance
        
        result = self.session.query(
            Series,
            func.count(Instance.id).label('instances_count')
        ).outerjoin(Instance).filter(
            Series.series_instance_uid == series_uid
        ).group_by(Series.id).first()
        
        if result:
            series, instances_count = result
            return {
                'series': series,
                'instances_count': instances_count
            }
        return None


class InstanceService:
    def __init__(self, session: Session) -> None:
        """Initialise le service avec une session de base de données.
        
        Args:
            session (Session): Session SQLAlchemy pour l'accès à la base de données
        """
        self.session = session

    def get_all_instances(self) -> List[Instance]:
        """Retourne toutes les instances DICOM.
        
        Returns:
            List[Instance]: Liste de toutes les instances dans la base de données
        """
        return self.session.query(Instance).all()

    def get_instance_by_uid(self, sop_instance_uid: str) -> Optional[Instance]:
        """Trouve une instance par son SOP Instance UID unique.
        
        Args:
            sop_instance_uid (str): L'UID unique de l'instance DICOM (SOP Instance UID)
            
        Returns:
            Optional[Instance]: L'instance trouvée ou None si non trouvée
        """
        return self.session.query(Instance).filter(
            Instance.sop_instance_uid == sop_instance_uid
        ).first()

    def create_instance(self, **kwargs: Any) -> Instance:
        """Crée une nouvelle instance DICOM avec les attributs spécifiés.
        
        Args:
            **kwargs: Attributs de l'instance (series_id, sop_instance_uid, instance_number, 
                     file_path, rows, columns, etc.)
            
        Returns:
            Instance: L'instance nouvellement créée
            
        Raises:
            ValueError: Si les attributs requis sont manquants
        """
        # Validation des champs requis
        required_fields = ['series_id', 'sop_instance_uid', 'file_path']
        for field in required_fields:
            if field not in kwargs:
                raise ValueError(f"Le champ requis '{field}' est manquant")
        
        instance = Instance(**kwargs)
        self.session.add(instance)
        return instance

    def update_instance(self, sop_instance_uid: str, **kwargs: Any) -> Optional[Instance]:
        """Met à jour une instance existante.
        
        Args:
            sop_instance_uid (str): SOP Instance UID de l'instance à mettre à jour
            **kwargs: Attributs à mettre à jour
            
        Returns:
            Optional[Instance]: L'instance mise à jour ou None si non trouvée
        """
        instance = self.get_instance_by_uid(sop_instance_uid)
        if instance:
            for key, value in kwargs.items():
                if value is not None:
                    setattr(instance, key, value)
            return instance
        return None

    def delete_instance(self, sop_instance_uid: str) -> bool:
        """Supprime une instance de la base de données.
        
        Args:
            sop_instance_uid (str): SOP Instance UID de l'instance à supprimer
            
        Returns:
            bool: True si l'instance a été supprimée, False si non trouvée
            
        Note:
            La suppression physique du fichier DICOM doit être gérée séparément
        """
        instance = self.get_instance_by_uid(sop_instance_uid)
        if instance:
            self.session.delete(instance)
            return True
        return False

    def get_instances_by_series_id(self, series_id: int) -> List[Instance]:
        """Retourne toutes les instances d'une série spécifique.
        
        Args:
            series_id (int): ID de la série parente
            
        Returns:
            List[Instance]: Liste des instances de la série, triées par instance_number
        """
        return self.session.query(Instance).filter(
            Instance.series_id == series_id
        ).order_by(Instance.instance_number).all()

    def get_instances_by_series_uid(self, series_instance_uid: str) -> List[Instance]:
        """Retourne toutes les instances d'une série spécifique par son UID.
        
        Args:
            series_instance_uid (str): UID de la série parente
            
        Returns:
            List[Instance]: Liste des instances de la série, triées par instance_number
        """
        from core.models import Series
        
        return self.session.query(Instance).join(Instance.series).filter(
            Series.series_instance_uid == series_instance_uid
        ).order_by(Instance.instance_number).all()

    def find_instances(self, **kwargs: Any) -> List[Instance]:
        """Recherche des instances basée sur des critères multiples.
        
        Args:
            **kwargs: Critères de recherche (series_id, instance_number, modality, etc.)
            
        Returns:
            List[Instance]: Liste des instances correspondant aux critères,
                           triées par series_id et instance_number
        """
        query = self.session.query(Instance)
        for key, value in kwargs.items():
            if value is not None:
                query = query.filter(getattr(Instance, key) == value)
        
        return query.order_by(Instance.series_id, Instance.instance_number).all()

    def get_instance_count_by_series(self, series_id: int) -> int:
        """Retourne le nombre d'instances dans une série.
        
        Args:
            series_id (int): ID de la série
            
        Returns:
            int: Nombre d'instances dans la série
        """
        from sqlalchemy import func
        
        return self.session.query(func.count(Instance.id)).filter(
            Instance.series_id == series_id
        ).scalar()

    def get_instance_with_series_info(self, sop_instance_uid: str) -> Optional[Dict[str, Any]]:
        """Retourne une instance avec les informations de sa série.
        
        Args:
            sop_instance_uid (str): SOP Instance UID de l'instance
            
        Returns:
            Optional[Dict]: Dictionnaire avec l'instance et les informations de sa série,
                           ou None si non trouvée
        """
        from core.models import Series
        
        result = self.session.query(Instance, Series).join(
            Instance.series
        ).filter(
            Instance.sop_instance_uid == sop_instance_uid
        ).first()
        
        if result:
            instance, series = result
            return {
                'instance': instance,
                'series': series,
                'series_instance_uid': series.series_instance_uid,
                'modality': series.modality
            }
        return None

    def get_instances_by_study_uid(self, study_instance_uid: str) -> List[Instance]:
        """Retourne toutes les instances d'une étude spécifique.
        
        Args:
            study_instance_uid (str): UID de l'étude parente
            
        Returns:
            List[Instance]: Liste des instances de l'étude, triées par série et instance
        """
        from core.models import Series, Study
        
        return self.session.query(Instance).join(
            Instance.series
        ).join(
            Series.study
        ).filter(
            Study.study_instance_uid == study_instance_uid
        ).order_by(
            Series.series_number, 
            Instance.instance_number
        ).all()

    def get_instance_file_path(self, sop_instance_uid: str) -> Optional[str]:
        """Retourne le chemin du fichier DICOM d'une instance.
        
        Args:
            sop_instance_uid (str): SOP Instance UID de l'instance
            
        Returns:
            Optional[str]: Chemin du fichier ou None si non trouvée
        """
        instance = self.get_instance_by_uid(sop_instance_uid)
        if instance:
            return instance.file_path
        return None


class LocationService:
    """
    Fournit des services pour gérer les lieux (Location).
    """

    def __init__(self, session: Session):
        self.session = session

    def get_location_by_id(self, location_id: int) -> Optional[Location]:
        try:
            return self.session.query(Location).filter(Location.location_id == location_id).first()
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du lieu {location_id}: {e}")
            raise

    def get_location_by_ris_id(self, ris_location_id: str) -> Optional[Location]:
        try:
            return self.session.query(Location).filter(Location.ris_location_id == ris_location_id).first()
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du lieu RIS {ris_location_id}: {e}")
            raise

    def get_location_by_pacs_id(self, pacs_location_id: str) -> Optional[Location]:
        try:
            return self.session.query(Location).filter(Location.pacs_location_id == pacs_location_id).first()
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du lieu PACS {pacs_location_id}: {e}")
            raise

    def create_location(self, nom: str, type: str, adresse: str,
                       ris_location_id: Optional[str] = None,
                       pacs_location_id: Optional[str] = None) -> Location:
        try:
            location = Location(
                nom=nom,
                type=type,
                adresse=adresse,
                ris_location_id=ris_location_id,
                pacs_location_id=pacs_location_id
            )
            self.session.add(location)
            self.session.flush()
            logger.info(f"Location créée : {location.location_id}")
            return location
        except Exception as e:
            logger.error(f"Erreur lors de la création du lieu : {e}")
            self.session.rollback()

            raise


