"""
Ce module définit le modèle de données et les services pour les informations sur les instances.
"""

from core.models import Instance  # Importez le modèle de base de données Instance
from sqlalchemy.orm import Session
from typing import List, Optional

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