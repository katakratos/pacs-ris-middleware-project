"""
Ce module définit le modèle de données et les services pour les informations sur les localisations.
"""

from database.models import Location  # Importez le modèle de base de données Location
from sqlalchemy.orm import Session
from typing import List, Optional

class LocationService:
    """
    Fournit des services pour gérer les informations sur les localisations.
    """

    def __init__(self, db_session: Session):
        """
        Initialise le service avec une session de base de données.

        Args:
            db_session: La session SQLAlchemy à utiliser.
        """
        self.db_session = db_session

    def get_location_by_id(self, location_id: int) -> Optional[Location]:
        """
        Récupère une localisation par son ID.

        Args:
            location_id: L'ID de la localisation à récupérer.

        Returns:
            La localisation si elle est trouvée, sinon None.
        """
        return self.db_session.query(Location).filter(Location.location_id == location_id).first()

    def get_all_locations(self) -> List[Location]:
        """
        Récupère toutes les localisations.

        Returns:
            Une liste de toutes les localisations.
        """
        return self.db_session.query(Location).all()

    def create_location(self, nom: str, adresse: str) -> Location:
        """
        Crée une nouvelle localisation.

        Args:
            nom: Le nom de la localisation.
            adresse: L'adresse de la localisation.

        Returns:
            La localisation nouvellement créée.
        """
        nouvelle_localisation = Location(nom=nom, adresse=adresse)
        self.db_session.add(nouvelle_localisation)
        self.db_session.commit()
        return nouvelle_localisation

    def update_location(self, location_id: int, nom: Optional[str] = None,
                        adresse: Optional[str] = None) -> Optional[Location]:
        """
        Met à jour les informations d'une localisation existante.

        Args:
            location_id: L'ID de la localisation à mettre à jour.
            nom: Le nouveau nom de la localisation (facultatif).
            adresse: La nouvelle adresse de la localisation (facultatif).

        Returns:
            La localisation mise à jour si elle est trouvée, sinon None.
        """
        localisation = self.get_location_by_id(location_id)
        if localisation:
            if nom is not None:
                localisation.nom = nom
            if adresse is not None:
                localisation.adresse = adresse
            self.db_session.commit()
            return localisation
        return None

    def delete_location(self, location_id: int) -> bool:
        """
        Supprime une localisation par son ID.

        Args:
            location_id: L'ID de la localisation à supprimer.

        Returns:
            True si la localisation est supprimée, False sinon.
        """
        localisation = self.get_location_by_id(location_id)
        if localisation:
            self.db_session.delete(localisation)
            self.db_session.commit()
            return True
        return False
