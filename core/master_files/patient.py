"""
Ce module définit le modèle de données et les services pour les informations sur les patients.
"""

from core.models import Patient  # Importez le modèle de base de données Patient
from sqlalchemy.orm import Session
from typing import List, Optional

class PatientService:
    """
    Fournit des services pour gérer les informations sur les patients.
    """

    def __init__(self, db_session: Session):
        """
        Initialise le service avec une session de base de données.

        Args:
            db_session: La session SQLAlchemy à utiliser.
        """
        self.db_session = db_session

    def get_patient_by_id(self, patient_id: str) -> Optional[Patient]:
        """
        Récupère un patient par son ID.

        Args:
            patient_id: L'ID du patient à récupérer.

        Returns:
            Le patient s'il est trouvé, sinon None.
        """
        return self.db_session.query(Patient).filter(Patient.patient_id == patient_id).first()

    def get_all_patients(self) -> List[Patient]:
        """
        Récupère tous les patients.

        Returns:
            Une liste de tous les patients.
        """
        return self.db_session.query(Patient).all()

    def create_patient(self, patient_id: str, nom: str, dob: str, sexe: str) -> Patient:
        """
        Crée un nouveau patient.

        Args:
            patient_id: L'ID du patient.
            nom: Le nom du patient.
            dob: La date de naissance du patient.
            sexe: Le sexe du patient.

        Returns:
            Le patient nouvellement créé.
        """
        nouveau_patient = Patient(patient_id=patient_id, nom=nom, dob=dob, sexe=sexe)
        self.db_session.add(nouveau_patient)
        self.db_session.commit()
        return nouveau_patient

    def update_patient(self, patient_id: str, nom: Optional[str] = None, dob: Optional[str] = None,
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
        patient = self.get_patient_by_id(patient_id)
        if patient:
            if nom is not None:
                patient.nom = nom
            if dob is not None:
                patient.dob = dob
            if sexe is not None:
                patient.sexe = sexe
            self.db_session.commit()
            return patient
        return None

    def delete_patient(self, patient_id: str) -> bool:
        """
        Supprime un patient par son ID.

        Args:
            patient_id: L'ID du patient à supprimer.

        Returns:
            True si le patient est supprimé, False sinon.
        """
        patient = self.get_patient_by_id(patient_id)
        if patient:
            self.db_session.delete(patient)
            self.db_session.commit()
            return True
        return False
