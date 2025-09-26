"""
Ce module définit le modèle de données et les services pour les informations sur les études.
"""

from core.models import Study  # Importez le modèle de base de données Study
from sqlalchemy.orm import Session
from typing import List, Optional

class StudyService:
    def __init__(self, session: Session):
        self.session = session
    
    def get_all_studies(self) -> List[Study]:
        """Retourne toutes les études"""
        return self.session.query(Study).all()
    
    def get_study_by_uid(self, study_instance_uid: str) -> Optional[Study]:
        """Trouve une étude par son UID. Retourne None si non trouvée."""
        return self.session.query(Study).filter(Study.study_instance_uid == study_instance_uid).first()
    
    def create_study(self, **kwargs: Any) -> Study:
        """Crée une nouvelle étude avec les paramètres donnés"""
        study = Study(**kwargs)
        self.session.add(study)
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