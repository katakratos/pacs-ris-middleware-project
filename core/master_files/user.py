"""
Ce module définit le modèle de données et les services pour les informations sur les utilisateurs du système.
"""

from core.models import SystemUser  # Importez le modèle de base de données SystemUser
from sqlalchemy.orm import Session
from typing import List, Optional

class UserService:
    """
    Fournit des services pour gérer les informations sur les utilisateurs du système.
    """

    def __init__(self, db_session: Session):
        """
        Initialise le service avec une session de base de données.

        Args:
            db_session: La session SQLAlchemy à utiliser.
        """
        self.db_session = db_session

    def get_user_by_id(self, user_id: int) -> Optional[SystemUser]:
        """
        Récupère un utilisateur par son ID.

        Args:
            user_id: L'ID de l'utilisateur à récupérer.

        Returns:
            L'utilisateur s'il est trouvé, sinon None.
        """
        return self.db_session.query(SystemUser).filter(SystemUser.user_id == user_id).first()

    def get_all_users(self) -> List[SystemUser]:
        """
        Récupère tous les utilisateurs.

        Returns:
            Une liste de tous les utilisateurs.
        """
        return self.db_session.query(SystemUser).all()

    def create_user(self, nom: str, email: str, role: str) -> SystemUser:
        """
        Crée un nouvel utilisateur.

        Args:
            nom: Le nom de l'utilisateur.
            email: L'adresse email de l'utilisateur.
            role: Le rôle de l'utilisateur.

        Returns:
            L'utilisateur nouvellement créé.
        """
        nouvel_utilisateur = SystemUser(nom=nom, email=email, role=role)
        self.db_session.add(nouvel_utilisateur)
        self.db_session.commit()
        return nouvel_utilisateur

    def update_user(self, user_id: int, nom: Optional[str] = None, email: Optional[str] = None,
                    role: Optional[str] = None) -> Optional[SystemUser]:
        """
        Met à jour les informations d'un utilisateur existant.

        Args:
            user_id: L'ID de l'utilisateur à mettre à jour.
            nom: Le nouveau nom de l'utilisateur (facultatif).
            email: La nouvelle adresse email de l'utilisateur (facultatif).
            role: Le nouveau rôle de l'utilisateur (facultatif).

        Returns:
            L'utilisateur mis à jour s'il est trouvé, sinon None.
        """
        utilisateur = self.get_user_by_id(user_id)
        if utilisateur:
            if nom is not None:
                utilisateur.nom = nom
            if email is not None:
                utilisateur.email = email
            if role is not None:
                utilisateur.role = role
            self.db_session.commit()
            return utilisateur
        return None

    def delete_user(self, user_id: int) -> bool:
        """
        Supprime un utilisateur par son ID.

        Args:
            user_id: L'ID de l'utilisateur à supprimer.

        Returns:
            True si l'utilisateur est supprimé, False sinon.
        """
        utilisateur = self.get_user_by_id(user_id)
        if utilisateur:
            self.db_session.delete(utilisateur)
            self.db_session.commit()
            return True
        return False
