"""
Tests d'intégration pour les interactions DICOM et HL7.
"""

import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime
import json
import logging

# Les imports suivants seraient ajustés en fonction de la structure réelle du projet
from core.services import PatientService, ExamService  # Importez les services que vous utilisez
from core.models import Patient, Exam  # Importez les modèles nécessaires
from core.dicom.utils import create_dicom_dataset  # Importez les fonctions DICOM nécessaires
from core.hl7.utils import create_hl7_message  # Importez les fonctions HL7 nécessaires
from core.mpm.mpm import MiddlewareProcessManager  # Importez le MPM

# Configuration de la journalisation
logger = logging.getLogger(__name__)

class TestDicomHl7Integration(unittest.TestCase):
    """
    Classe de test d'intégration pour tester les interactions entre DICOM et HL7.

    Ce test simule la réception de données DICOM, la génération d'un message HL7 correspondant
    et la vérification que les informations sont correctement traitées et stockées.
    """

    def setUp(self):
        """
        Configure les mocks et les données pour chaque test.
        """
        self.mock_db_session = MagicMock()
        self.mock_event_service = MagicMock()
        self.mock_dicom_service = MagicMock()
        self.mock_hl7_service = MagicMock()
        self.mock_config = {
            "some_config_key": "some_config_value",
            "dicom_listener_port": 104,  # Port DICOM fictif
            "hl7_listener_port": 2575,    # Port HL7 fictif
        }

        # Crée une instance de MiddlewareProcessManager avec les mocks
        self.mpm = MiddlewareProcessManager(
            db_session=self.mock_db_session,
            event_service=self.mock_event_service,
            dicom_service=self.mock_dicom_service,
            hl7_service=self.mock_hl7_service,
            config=self.mock_config,
        )
        self.mpm.logger = MagicMock()  # Mock le logger pour éviter les sorties de log

        # Crée des instances de Patient et Exam pour une utilisation cohérente des données
        self.patient_data = {
            "patient_id": "12345",
            "nom": "Doe^John",
            "dob": datetime(1990, 5, 15),
            "sexe": "M",
        }
        self.patient = Patient(**self.patient_data)

        self.exam_data = {
            "exam_id": 1,
            "patient_id": "12345",
            "exam_code": "XRAY-001",
            "date": datetime(2024, 1, 20),
        }
        self.exam = Exam(**self.exam_data)

    @patch("core.mpm.mpm.MiddlewareProcessManager.handle_dicom_event")  # Patch le MPM
    @patch("core.mpm.mpm.MiddlewareProcessManager.handle_hl7_event")  # Patch le MPM
    def test_dicom_hl7_integration_scenario(self, mock_handle_hl7_event, mock_handle_dicom_event):
        """
        Teste un scénario d'intégration complet DICOM et HL7.

        Ce test simule la réception de données DICOM, la génération du message HL7 correspondant,
        et vérifie que les données du patient et de l'examen sont correctement traitées.
        """
        # 1. Simuler la réception de données DICOM
        dicom_elements = {
            "PatientID": self.patient_data["patient_id"],
            "PatientName": self.patient_data["nom"],
            "PatientBirthDate": self.patient_data["dob"].strftime("%Y%m%d"),
            "PatientSex": self.patient_data["sexe"],
            "StudyInstanceUID": "1.2.3.4.5",  # Exemple d'UID
            "SeriesInstanceUID": "6.7.8.9.10",
            "Image পরে UID": "11.12.13.14.15",
            "AcquisitionDate": datetime(2024, 1, 20),
            "Modality": "XR",  # Rayon X
        }
        mock_dicom_dataset = create_dicom_dataset(dicom_elements)

        # Créer un mock d'événement DICOM
        mock_dicom_event = MagicMock(
            event_type="DICOM_RECEIVED",
            description="DICOM data received",
            metadata={"file_path": "/path/to/dicom.dcm"},  # Chemin fictif
        )

        # Configurer le comportement du mock mpm pour simuler la réception de DICOM
        mock_handle_dicom_event.return_value = {"processed": True, "patient_id": self.patient_data["patient_id"], "exam_code": "XRAY-001"}  # Inclure les données nécessaires

        # 2. Simuler la génération d'un message HL7 par le système (dans la réalité, cela se ferait après le traitement DICOM)
        hl7_message = create_hl7_message(
            message_type="ADT",
            trigger_event="A01",  # Admission d'un patient
            sending_application="MRIMS",
            sending_facility="MyFacility",
            receiving_application="HIS",  # Système d'information hospitalier
            receiving_facility="TheirFacility",
            segments=["MSH", "PID", "PV1"],
            fields={
                "PID-3": self.patient_data["patient_id"],
                "PID-5": [self.patient_data["nom"].split("^")[0], self.patient_data["nom"].split("^")[1]],
                "PID-7": self.patient_data["dob"],
                "PID-8": self.patient_data["sexe"],
                "PV1-1": "I",  # Inpatient
                "PV1-3": "RADIOLOGY",  # Service de radiologie
            },
        )
        mock_hl7_event = MagicMock(
            event_type="HL7_MESSAGE_SENT",  # Ou HL7_MESSAGE_RECEIVED, selon le point de vue
            description="HL7 ADT^A01 message sent",
            metadata={"message_content": hl7_message},
        )

        mock_handle_hl7_event.return_value = {"processed": True}

        # 3. Simuler le traitement des données par le MPM
        #    Cela impliquerait normalement l'appel des services DICOM et HL7 réels
        #    Mais ici, nous utilisons des mocks pour contrôler le comportement
        with patch("core.services.PatientService", return_value=MagicMock(
                get_patient_by_id=MagicMock(return_value=None),  # Simulate patient non trouvé initialement
                create_patient=MagicMock(return_value=self.patient),
                update_patient=MagicMock(return_value=self.patient),
            )) as mock_patient_service_class, \
            patch("core.services.ExamService", return_value=MagicMock(
                get_exam_by_id=MagicMock(return_value=None),
                create_exam=MagicMock(return_value=self.exam),
                get_exams_by_patient_id=MagicMock(return_value=[self.exam]),
            )) as mock_exam_service_class:

            # Simuler la logique du MPM
            self.mpm.handle_dicom_event(mock_dicom_event)  # Simule le traitement de l'événement DICOM
            self.mpm.handle_hl7_event(mock_hl7_event)  # Simule le traitement de l'événement HL7

            # Vérifications :
            # 4. Vérifier que les services ont été appelés avec les bons arguments et que les données ont été stockées.

            # Vérifier que PatientService.create_patient a été appelé avec les données du patient
            mock_patient_service_instance = mock_patient_service_class.return_value
            mock_patient_service_instance.create_patient.assert_called_once_with(
                patient_id=self.patient_data["patient_id"],
                nom=self.patient_data["nom"],
                dob=self.patient_data["dob"],
                sexe=self.patient_data["sexe"],
            )

            # Vérifier que ExamService.create_exam a été appelé avec les détails de l'examen
            mock_exam_service_instance = mock_exam_service_class.return_value
            mock_exam_service_instance.create_exam.assert_called_once_with(
                patient_id=self.patient_data["patient_id"],
                exam_code="XRAY-001",  # Ceci devrait provenir du traitement DICOM
                date=datetime(2024, 1, 20),
            )

            # Vérifier que la session de la base de données a été committée au moins deux fois (une fois pour chaque événement)
            self.assertEqual(self.mock_db_session.commit.call_count, 2)


if __name__ == "__main__":
    unittest.main()

