"""
Ce module définit les modèles de données et les services pour le lexique de données.
"""

from database.models import Lexicon  # Importez le modèle de base de données Lexicon
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime

class LexiconService:
    """
    Fournit des services pour gérer le lexique de données.
    """

    def __init__(self, db_session: Session):
        """
        Initialise le service avec une session de base de données.

        Args:
            db_session: La session SQLAlchemy à utiliser.
        """
        self.db_session = db_session

    def get_lexicon_by_id(self, lexicon_id: int) -> Optional[Lexicon]:
        """
        Récupère une entrée du lexique par son ID.

        Args:
            lexicon_id: L'ID de l'entrée du lexique à récupérer.

        Returns:
            L'entrée du lexique si elle est trouvée, sinon None.
        """
        return self.db_session.query(Lexicon).filter(Lexicon.lexicon_id == lexicon_id).first()

    def get_all_lexicon_entries(self) -> List[Lexicon]:
        """
        Récupère toutes les entrées du lexique.

        Returns:
            Une liste de toutes les entrées du lexique.
        """
        return self.db_session.query(Lexicon).all()

    def create_lexicon_entry(self, code: str, display_name: str, description: str,
                             standard: str, version: str,
                             metadata: Optional[Dict[str, Any]] = None) -> Lexicon:
        """
        Crée une nouvelle entrée dans le lexique de données.

        Args:
            code: Le code de l'élément de données.
            display_name: Le nom d'affichage de l'élément de données.
            description: Une description de l'élément de données.
            standard: Le standard auquel appartient l'élément de données (par exemple, DICOM, HL7).
            version: La version du standard.
            metadata: (Facultatif) Métadonnées supplémentaires associées à l'entrée du lexique.

        Returns:
            L'entrée de lexique nouvellement créée.
        """
        nouvelle_entree = Lexicon(
            code=code,
            display_name=display_name,
            description=description,
            standard=standard,
            version=version,
            metadata=metadata,
            created_at=datetime.utcnow() # Ajout d'un timestamp
        )
        self.db_session.add(nouvelle_entree)
        self.db_session.commit()
        return nouvelle_entree

    def update_lexicon_entry(self, lexicon_id: int, code: Optional[str] = None,
                            display_name: Optional[str] = None, description: Optional[str] = None,
                            standard: Optional[str] = None, version: Optional[str] = None,
                            metadata: Optional[Dict[str, Any]] = None) -> Optional[Lexicon]:
        """
        Met à jour les informations d'une entrée de lexique existante.

        Args:
            lexicon_id: L'ID de l'entrée de lexique à mettre à jour.
            code: Le nouveau code de l'élément de données (facultatif).
            display_name: Le nouveau nom d'affichage de l'élément de données (facultatif).
            description: La nouvelle description de l'élément de données (facultatif).
            standard: Le nouveau standard de l'élément de données (facultatif).
            version: La nouvelle version du standard (facultatif).
            metadata: Les nouvelles métadonnées (facultatif).

        Returns:
            L'entrée de lexique mise à jour si elle est trouvée, sinon None.
        """
        entree_lexique = self.get_lexicon_by_id(lexicon_id)
        if entree_lexique:
            if code is not None:
                entree_lexique.code = code
            if display_name is not None:
                entree_lexique.display_name = display_name
            if description is not None:
                entree_lexique.description = description
            if standard is not None:
                entree_lexique.standard = standard
            if version is not None:
                entree_lexique.version = version
            if metadata is not None:
                entree_lexique.metadata = metadata
            entree_lexique.updated_at = datetime.utcnow() # Ajout d'un timestamp de mise à jour
            self.db_session.commit()
            return entree_lexique
        return None

    def delete_lexicon_entry(self, lexicon_id: int) -> bool:
        """
        Supprime une entrée de lexique par son ID.

        Args:
            lexicon_id: L'ID de l'entrée de lexique à supprimer.

        Returns:
            True si l'entrée de lexique est supprimée, False sinon.
        """
        entree_lexique = self.get_lexicon_by_id(lexicon_id)
        if entree_lexique:
            self.db_session.delete(entree_lexique)
            self.db_session.commit()
            return True
        return False

    def get_lexicon_entries_by_standard(self, standard: str) -> List[Lexicon]:
        """
        Récupère toutes les entrées du lexique pour un standard donné.

        Args:
            standard: Le standard à filtrer (par exemple, 'DICOM', 'HL7').

        Returns:
            Une liste des entrées de lexique pour le standard spécifié.
        """
        return self.db_session.query(Lexicon).filter(Lexicon.standard == standard).all()
