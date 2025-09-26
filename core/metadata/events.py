"""
Ce module définit les modèles de données et les services pour le catalogue d'événements.
"""

from core.models import Event  # Importez le modèle de base de données Event
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime

class EventService:
    """
    Fournit des services pour gérer le catalogue d'événements.
    """

    def __init__(self, db_session: Session):
        """
        Initialise le service avec une session de base de données.

        Args:
            db_session: La session SQLAlchemy à utiliser.
        """
        self.db_session = db_session

    def get_event_by_id(self, event_id: int) -> Optional[Event]:
        """
        Récupère un événement par son ID.

        Args:
            event_id: L'ID de l'événement à récupérer.

        Returns:
            L'événement s'il est trouvé, sinon None.
        """
        return self.db_session.query(Event).filter(Event.event_id == event_id).first()

    def get_all_events(self) -> List[Event]:
        """
        Récupère tous les événements.

        Returns:
            Une liste de tous les événements.
        """
        return self.db_session.query(Event).all()

    def create_event(self, event_type: str, description: str, handler: str,
                     metadata: Optional[Dict[str, Any]] = None) -> Event:
        """
        Crée un nouvel événement.

        Args:
            event_type: Le type d'événement (par exemple, 'DICOM_RECEIVED', 'HL7_MESSAGE_RECEIVED').
            description: Une description de l'événement.
            handler: Le nom du gestionnaire qui traite l'événement.
            metadata: (Facultatif) Métadonnées supplémentaires associées à l'événement.

        Returns:
            L'événement nouvellement créé.
        """
        nouveau_evenement = Event(
            event_type=event_type,
            description=description,
            handler=handler,
            metadata=metadata,
            created_at=datetime.utcnow()  # Ajouter un horodatage
        )
        self.db_session.add(nouveau_evenement)
        self.db_session.commit()
        return nouveau_evenement

    def update_event(self, event_id: int, event_type: Optional[str] = None,
                     description: Optional[str] = None, handler: Optional[str] = None,
                     metadata: Optional[Dict[str, Any]] = None) -> Optional[Event]:
        """
        Met à jour les informations d'un événement existant.

        Args:
            event_id: L'ID de l'événement à mettre à jour.
            event_type: Le nouveau type d'événement (facultatif).
            description: La nouvelle description de l'événement (facultatif).
            handler: Le nouveau nom du gestionnaire (facultatif).
            metadata: Les nouvelles métadonnées (facultatif).

        Returns:
            L'événement mis à jour s'il est trouvé, sinon None.
        """
        evenement = self.get_event_by_id(event_id)
        if evenement:
            if event_type is not None:
                evenement.event_type = event_type
            if description is not None:
                evenement.description = description
            if handler is not None:
                evenement.handler = handler
            if metadata is not None:
                evenement.metadata = metadata
            evenement.updated_at = datetime.utcnow() # Ajouter un horodatage de mise à jour
            self.db_session.commit()
            return evenement
        return None

    def delete_event(self, event_id: int) -> bool:
        """
        Supprime un événement par son ID.

        Args:
            event_id: L'ID de l'événement à supprimer.

        Returns:
            True si l'événement est supprimé, False sinon.
        """
        evenement = self.get_event_by_id(event_id)
        if evenement:
            self.db_session.delete(evenement)
            self.db_session.commit()
            return True
        return False

    def get_events_by_type(self, event_type: str) -> List[Event]:
        """
        Récupère tous les événements d'un type donné.

        Args:
            event_type: Le type d'événement à récupérer.

        Returns:
            Une liste des événements du type spécifié.
        """
        return self.db_session.query(Event).filter(Event.event_type == event_type).all()
