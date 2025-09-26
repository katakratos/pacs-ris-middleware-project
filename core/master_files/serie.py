"""
Ce module définit le modèle de données et les services pour les informations sur les séries.
"""

from core.models import Series  # Importez le modèle de base de données Séries
from sqlalchemy.orm import Session
from typing import List, Optional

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