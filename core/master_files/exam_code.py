"""
Ce module définit le modèle de données et les services pour les codes d'examen.
"""

from core.models import ExamCode  # Importez le modèle de base de données ExamCode
from sqlalchemy.orm import Session
from typing import List, Optional

class ExamCodeService:
    """
    Fournit des services pour gérer les codes d'examen.
    """

    def __init__(self, db_session: Session):
        """
        Initialise le service avec une session de base de données.

        Args:
            db_session: La session SQLAlchemy à utiliser.
        """
        self.db_session = db_session

    def get_exam_code_by_id(self, exam_code_id: int) -> Optional[ExamCode]:
        """
        Récupère un code d'examen par son ID.

        Args:
            exam_code_id: L'ID du code d'examen à récupérer.

        Returns:
            Le code d'examen s'il est trouvé, sinon None.
        """
        return self.db_session.query(ExamCode).filter(ExamCode.exam_code_id == exam_code_id).first()

    def get_all_exam_codes(self) -> List[ExamCode]:
        """
        Récupère tous les codes d'examen.

        Returns:
            Une liste de tous les codes d'examen.
        """
        return self.db_session.query(ExamCode).all()

    def create_exam_code(self, code: str, description: str) -> ExamCode:
        """
        Crée un nouveau code d'examen.

        Args:
            code: Le code de l'examen.
            description: La description du code d'examen.

        Returns:
            Le code d'examen nouvellement créé.
        """
        nouveau_code = ExamCode(code=code, description=description)
        self.db_session.add(nouveau_code)
        self.db_session.commit()
        return nouveau_code

    def update_exam_code(self, exam_code_id: int, code: Optional[str] = None,
                         description: Optional[str] = None) -> Optional[ExamCode]:
        """
        Met à jour les informations d'un code d'examen existant.

        Args:
            exam_code_id: L'ID du code d'examen à mettre à jour.
            code: Le nouveau code de l'examen (facultatif).
            description: La nouvelle description du code d'examen (facultatif).

        Returns:
            Le code d'examen mis à jour s'il est trouvé, sinon None.
        """
        code_examen = self.get_exam_code_by_id(exam_code_id)
        if code_examen:
            if code is not None:
                code_examen.code = code
            if description is not None:
                code_examen.description = description
            self.db_session.commit()
            return code_examen
        return None

    def delete_exam_code(self, exam_code_id: int) -> bool:
        """
        Supprime un code d'examen par son ID.

        Args:
            exam_code_id: L'ID du code d'examen à supprimer.

        Returns:
            True si le code d'examen est supprimé, False sinon.
        """
        code_examen = self.get_exam_code_by_id(exam_code_id)
        if code_examen:
            self.db_session.delete(code_examen)
            self.db_session.commit()
            return True
        return False
