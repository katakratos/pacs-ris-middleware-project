"""
Tests unitaires pour les composants du dossier core/master_files.
"""

import unittest
from unittest.mock import MagicMock
from datetime import datetime
from core.services import PatientService, ExamService
from core.models import Patient, Exam

class TestPatientService(unittest.TestCase):
    """
    Classe de test pour le service PatientService.
    """

    def setUp(self):
        """
        Configure les mocks et les données pour chaque test.
        """
        self.mock_db_session = MagicMock()
        self.patient_service = PatientService(self.mock_db_session)

        # Créez des instances de Patient directement pour les utiliser dans les tests
        self.patient_data = {
            "patient_id": "123",
            "nom": "Doe, John",
            "dob": datetime(1990, 5, 15),
            "sexe": "M"
        }
        self.patient = Patient(**self.patient_data)  # Créez une instance de Patient

    def test_get_patient_by_id(self):
        """
        Teste la récupération d'un patient par ID.
        """
        # Configure le mock pour retourner le patient lorsqu'il est interrogé avec l'ID correct
        self.mock_db_session.query(Patient).filter().first.return_value = self.patient

        # Appelle la méthode à tester
        retrieved_patient = self.patient_service.get_patient_by_id("123")

        # Vérifie que la méthode a retourné le patient correct
        self.assertEqual(retrieved_patient, self.patient)
        self.mock_db_session.query(Patient).filter().first.assert_called_once_with(Patient.patient_id == "123")

    def test_get_patient_by_id_not_found(self):
        """
        Teste la récupération d'un patient par ID lorsque le patient n'existe pas.
        """
        # Configure le mock pour retourner None lorsque le patient n'est pas trouvé
        self.mock_db_session.query(Patient).filter().first.return_value = None

        # Appelle la méthode à tester
        retrieved_patient = self.patient_service.get_patient_by_id("nonexistent_id")

        # Vérifie que la méthode a retourné None
        self.assertIsNone(retrieved_patient)
        self.mock_db_session.query(Patient).filter().first.assert_called_once_with(Patient.patient_id == "nonexistent_id")

    def test_create_patient(self):
        """
        Teste la création d'un nouveau patient.
        """
        # Configure le mock pour retourner None lors de la vérification de l'existence du patient
        self.mock_db_session.query(Patient).filter().first.return_value = None
        # Configure le mock pour ajouter et commiter le nouveau patient
        self.mock_db_session.add.return_value = None
        self.mock_db_session.commit.return_value = None

        # Appelle la méthode à tester
        nouveau_patient = self.patient_service.create_patient(
            patient_id=self.patient_data["patient_id"],
            nom=self.patient_data["nom"],
            dob=self.patient_data["dob"],
            sexe=self.patient_data["sexe"]
        )

        # Vérifie que la méthode a retourné un nouveau patient
        self.assertIsInstance(nouveau_patient, Patient)
        self.assertEqual(nouveau_patient.patient_id, self.patient_data["patient_id"])
        self.assertEqual(nouveau_patient.nom, self.patient_data["nom"])
        self.assertEqual(nouveau_patient.dob, self.patient_data["dob"])
        self.assertEqual(nouveau_patient.sexe, self.patient_data["sexe"])

        # Vérifie que les méthodes add et commit ont été appelées
        self.mock_db_session.add.assert_called_once()
        self.mock_db_session.commit.assert_called_once()

    def test_create_patient_duplicate_id(self):
        """
        Teste la création d'un patient avec un ID en double.
        """
        # Configure le mock pour retourner un patient existant lors de la vérification de l'ID
        self.mock_db_session.query(Patient).filter().first.return_value = self.patient

        # Vérifie qu'une ValueError est levée
        with self.assertRaises(ValueError):
            self.patient_service.create_patient(
                patient_id=self.patient_data["patient_id"],
                nom=self.patient_data["nom"],
                dob=self.patient_data["dob"],
                sexe=self.patient_data["sexe"]
            )

        # Vérifie que les méthodes add et commit n'ont pas été appelées
        self.mock_db_session.add.assert_not_called()
        self.mock_db_session.commit.assert_not_called()

    def test_update_patient(self):
        """
        Teste la mise à jour d'un patient existant.
        """
        # Configure le mock pour retourner le patient existant
        self.mock_db_session.query(Patient).filter().first.return_value = self.patient
        self.mock_db_session.commit.return_value = None

        # Appelle la méthode à tester
        nouveau_nom = "Doe, Jane"
        patient_modifie = self.patient_service.update_patient(self.patient_data["patient_id"], nom=nouveau_nom)

        # Vérifie que la méthode a retourné le patient mis à jour
        self.assertEqual(patient_modifie, self.patient)
        self.assertEqual(patient_modifie.nom, nouveau_nom)
        self.mock_db_session.commit.assert_called_once()

    def test_update_patient_not_found(self):
        """
        Teste la mise à jour d'un patient qui n'existe pas.
        """
        # Configure le mock pour retourner None si le patient n'est pas trouvé
        self.mock_db_session.query(Patient).filter().first.return_value = None

        # Appelle la méthode à tester
        patient_modifie = self.patient_service.update_patient("nonexistent_id", nom="New Name")

        # Vérifie que la méthode a retourné None
        self.assertIsNone(patient_modifie)
        self.mock_db_session.commit.assert_not_called()

    def test_delete_patient(self):
        """
        Teste la suppression d'un patient existant.
        """
        # Configure le mock pour retourner le patient existant pour la suppression
        self.mock_db_session.query(Patient).filter().first.return_value = self.patient
        self.mock_db_session.delete.return_value = None
        self.mock_db_session.commit.return_value = None

        # Appelle la méthode à tester
        supprime_avec_succes = self.patient_service.delete_patient(self.patient_data["patient_id"])

        # Vérifie que la méthode a retourné True
        self.assertTrue(supprime_avec_succes)
        self.mock_db_session.delete.assert_called_once_with(self.patient)
        self.mock_db_session.commit.assert_called_once()

    def test_delete_patient_not_found(self):
        """
        Teste la suppression d'un patient qui n'existe pas.
        """
        # Configure le mock pour retourner None si le patient n'est pas trouvé
        self.mock_db_session.query(Patient).filter().first.return_value = None

        # Appelle la méthode à tester
        supprime_avec_succes = self.patient_service.delete_patient("nonexistent_id")

        # Vérifie que la méthode a retourné False
        self.assertFalse(supprime_avec_succes)
        self.mock_db_session.delete.assert_not_called()
        self.mock_db_session.commit.assert_not_called()

class TestExamService(unittest.TestCase):
    """
    Classe de test pour le service ExamService.
    """

    def setUp(self):
        """
        Configure les mocks et les données pour chaque test.
        """
        self.mock_db_session = MagicMock()
        self.exam_service = ExamService(self.mock_db_session)

        # Crée des exemples d'examens pour les tests
        self.exam_data = {
            "exam_id": 1,
            "patient_id": "123",
            "exam_code": "XRAY-001",
            "date": datetime(2024, 1, 15)
        }
        self.exam = Exam(**self.exam_data)

    def test_get_exam_by_id(self):
        """
        Teste la récupération d'un examen par ID.
        """
        # Configure le mock pour retourner l'examen lorsqu'il est interrogé par l'ID
        self.mock_db_session.query(Exam).filter().first.return_value = self.exam

        # Appelle la méthode à tester
        retrieved_exam = self.exam_service.get_exam_by_id(1)

        # Vérifie que la méthode a retourné l'examen correct
        self.assertEqual(retrieved_exam, self.exam)
        self.mock_db_session.query(Exam).filter().first.assert_called_once_with(Exam.exam_id == 1)

    def test_get_exam_by_id_not_found(self):
        """
        Teste la récupération d'un examen par ID lorsque l'examen n'existe pas.
        """
        # Configure le mock pour retourner None lorsque l'examen n'est pas trouvé
        self.mock_db_session.query(Exam).filter().first.return_value = None

        # Appelle la méthode à tester
        retrieved_exam = self.exam_service.get_exam_by_id(999)

        # Vérifie que la méthode a retourné None
        self.assertIsNone(retrieved_exam)
        self.mock_db_session.query(Exam).filter().first.assert_called_once_with(Exam.exam_id == 999)

    def test_create_exam(self):
        """
        Teste la création d'un nouvel examen.
        """
        # Configure le mock pour ajouter et commiter le nouvel examen
        self.mock_db_session.add.return_value = None
        self.mock_db_session.commit.return_value = None

        # Appelle la méthode à tester
        nouveau_examen = self.exam_service.create_exam(
            patient_id=self.exam_data["patient_id"],
            exam_code=self.exam_data["exam_code"],
            date=self.exam_data["date"]
        )

        # Vérifie que la méthode a retourné un nouvel examen
        self.assertIsInstance(nouveau_examen, Exam)
        self.assertEqual(nouveau_examen.patient_id, self.exam_data["patient_id"])
        self.assertEqual(nouveau_examen.exam_code, self.exam_data["exam_code"])
        self.assertEqual(nouveau_examen.date, self.exam_data["date"])

        # Vérifie que les méthodes add et commit ont été appelées
        self.mock_db_session.add.assert_called_once()
        self.mock_db_session.commit.assert_called_once()

    def test_update_exam(self):
        """
        Teste la mise à jour d'un examen existant.
        """
        # Configure le mock pour retourner l'examen existant
        self.mock_db_session.query(Exam).filter().first.return_value = self.exam
        self.mock_db_session.commit.return_value = None

        # Appelle la méthode à tester
        nouveau_code = "XRAY-002"
        examen_modifie = self.exam_service.update_exam(self.exam_data["exam_id"], exam_code=nouveau_code)

        # Vérifie que la méthode a retourné l'examen mis à jour
        self.assertEqual(examen_modifie, self.exam)
        self.assertEqual(examen_modifie.exam_code, nouveau_code)
        self.mock_db_session.commit.assert_called_once()

    def test_update_exam_not_found(self):
        """
        Teste la mise à jour d'un examen qui n'existe pas.
        """
        # Configure le mock pour retourner None si l'examen n'est pas trouvé
        self.mock_db_session.query(Exam).filter().first.return_value = None

        # Appelle la méthode à tester
        examen_modifie = self.exam_service.update_exam(999, exam_code="New Code")

        # Vérifie que la méthode a retourné None
        self.assertIsNone(examen_modifie)
        self.mock_db_session.commit.assert_not_called()

    def test_delete_exam(self):
        """
        Teste la suppression d'un examen existant.
        """
        # Configure le mock pour retourner l'examen existant pour la suppression
        self.mock_db_session.query(Exam).filter().first.return_value = self.exam
        self.mock_db_session.delete.return_value = None
        self.mock_db_session.commit.return_value = None

        # Appelle la méthode à tester
        supprime_avec_succes = self.exam_service.delete_exam(self.exam_data["exam_id"])

        # Vérifie que la méthode a retourné True
        self.assertTrue(supprime_avec_succes)
        self.mock_db_session.delete.assert_called_once_with(self.exam)
        self.mock_db_session.commit.assert_called_once()

    def test_delete_exam_not_found(self):
        """
        Teste la suppression d'un examen qui n'existe pas.
        """
        # Configure le mock pour retourner None si l'examen n'est pas trouvé
        self.mock_db_session.query(Exam).filter().first.return_value = None

        # Appelle la méthode à tester
        supprime_avec_succes = self.exam_service.delete_exam(999)

        # Vérifie que la méthode a retourné False
        self.assertFalse(supprime_avec_succes)
        self.mock_db_session.delete.assert_not_called()
        self.mock_db_session.commit.assert_not_called()

if __name__ == '__main__':
    unittest.main()
