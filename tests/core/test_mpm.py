"""
Tests unitaires pour les composants du dossier core/mpm.
"""

import unittest
from unittest.mock import MagicMock, patch
from core.mpm.mpm import MiddlewareProcessManager  # Assurez-vous que le chemin d'importation est correct
from core.models import Event  # Importez également le modèle Event
from datetime import datetime
import logging

class TestMiddlewareProcessManager(unittest.TestCase):
    """
    Classe de test pour le MiddlewareProcessManager.
    """

    def setUp(self):
        """
        Configure les mocks et les données pour chaque test.
        """
        self.mock_db_session = MagicMock()
        self.mock_event_service = MagicMock()  # Créez un mock pour EventService
        self.mock_dicom_service = MagicMock()
        self.mock_hl7_service = MagicMock()
        self.mock_config = {"some_config_key": "some_config_value"}  # Exemple de configuration

        # Crée une instance de MiddlewareProcessManager avec les mocks
        self.mpm = MiddlewareProcessManager(
            db_session=self.mock_db_session,
            event_service=self.mock_event_service,  # Passez le mock EventService
            dicom_service=self.mock_dicom_service,
            hl7_service=self.mock_hl7_service,
            config=self.mock_config
        )
        self.mpm.logger = MagicMock()  # Mock le logger pour éviter les sorties de log pendant les tests

    def test_handle_dicom_event(self):
        """
        Teste la gestion d'un événement DICOM.
        """
        # Crée un événement DICOM mock
        mock_dicom_event = Event(
            event_id=1,
            event_type="DICOM_RECEIVED",
            description="DICOM data received",
            handler="test_handler",
            created_at=datetime.now(),
            metadata={"file_path": "/path/to/dicom.dcm"}
        )

        # Configure le comportement du mock dicom_service
        self.mock_dicom_service.process_dicom_data.return_value = {"processed": True}

        # Configure le comportement du mock event_service pour la création d'événements.
        self.mock_event_service.create_event.return_value = mock_dicom_event

        # Appelle la méthode à tester
        result = self.mpm.handle_dicom_event(mock_dicom_event)

        # Vérifie que dicom_service a été appelé avec les données DICOM correctes
        self.mock_dicom_service.process_dicom_data.assert_called_once_with("/path/to/dicom.dcm")

        # Vérifie que la méthode a retourné le résultat attendu
        self.assertEqual(result, {"processed": True})

        # Vérifie que event_service.create_event a été appelé pour enregistrer l'événement de traitement.
        self.mock_event_service.create_event.assert_called_once()

        # Vérifie que la session de la base de données a été committée.
        self.mock_db_session.commit.assert_called_once()

    def test_handle_dicom_event_error(self):
        """
        Teste la gestion d'une erreur lors du traitement d'un événement DICOM.
        """
        # Crée un événement DICOM mock
        mock_dicom_event = Event(
            event_id=1,
            event_type="DICOM_RECEIVED",
            description="DICOM data received",
            handler="test_handler",
            created_at=datetime.now(),
            metadata={"file_path": "/path/to/dicom.dcm"}
        )

        # Configure le mock dicom_service pour lever une exception
        self.mock_dicom_service.process_dicom_data.side_effect = Exception("DICOM processing failed")

        # Configure le mock event_service pour la création d'événements
        self.mock_event_service.create_event.return_value = mock_dicom_event

        # Appelle la méthode à tester et vérifie qu'elle lève une exception
        with self.assertRaises(Exception) as context:
            self.mpm.handle_dicom_event(mock_dicom_event)
        self.assertEqual(str(context.exception), "DICOM processing failed")

        # Vérifie que la session de la base de données a fait l'objet d'un rollback.
        self.mock_db_session.rollback.assert_called_once()
        self.mock_db_session.commit.assert_not_called()

    def test_handle_hl7_event(self):
        """
        Teste la gestion d'un événement HL7.
        """
        # Crée un événement HL7 mock
        mock_hl7_event = Event(
            event_id=2,
            event_type="HL7_MESSAGE_RECEIVED",
            description="HL7 message received",
            handler="test_handler",
            created_at=datetime.now(),
            metadata={"message_content": "HL7 message string"}
        )

        # Configure le comportement du mock hl7_service
        self.mock_hl7_service.process_hl7_message.return_value = {"processed": True}

        # Configure le mock event_service pour la création d'événements.
        self.mock_event_service.create_event.return_value = mock_hl7_event

        # Appelle la méthode à tester
        result = self.mpm.handle_hl7_event(mock_hl7_event)

        # Vérifie que hl7_service a été appelé avec le message HL7 correct
        self.mock_hl7_service.process_hl7_message.assert_called_once_with("HL7 message string")

        # Vérifie que la méthode a retourné le résultat attendu
        self.assertEqual(result, {"processed": True})

        # Vérifie que event_service.create_event a été appelé pour enregistrer l'événement de traitement.
        self.mock_event_service.create_event.assert_called_once()

        # Vérifie que la session de la base de données a été committée.
        self.mock_db_session.commit.assert_called_once()

    def test_handle_hl7_event_error(self):
        """
        Teste la gestion d'une erreur lors du traitement d'un événement HL7.
        """
        # Crée un événement HL7 mock
        mock_hl7_event = Event(
            event_id=2,
            event_type="HL7_MESSAGE_RECEIVED",
            description="HL7 message received",
            handler="test_handler",
            created_at=datetime.now(),
            metadata={"message_content": "HL7 message string"}
        )

        # Configure le mock hl7_service pour lever une exception
        self.mock_hl7_service.process_hl7_message.side_effect = Exception("HL7 processing failed")

        # Configure le mock event_service pour la création d'événements
        self.mock_event_service.return_value = mock_hl7_event

        # Appelle la méthode à tester et vérifie qu'elle lève une exception
        with self.assertRaises(Exception) as context:
            self.mpm.handle_hl7_event(mock_hl7_event)
        self.assertEqual(str(context.exception), "HL7 processing failed")

        # Vérifie que la session de la base de données a fait l'objet d'un rollback.
        self.mock_db_session.rollback.assert_called_once()
        self.mock_db_session.commit.assert_not_called()

    def test_handle_event_unknown_event_type(self):
        """
        Teste la gestion d'un événement avec un type d'événement inconnu.
        """
        # Crée un événement avec un type inconnu
        mock_unknown_event = Event(
            event_id=3,
            event_type="UNKNOWN_EVENT",
            description="Unknown event",
            handler="test_handler",
            created_at=datetime.now(),
            metadata={}
        )

        # Appelle la méthode à tester
        with self.assertRaises(ValueError) as context:
            self.mpm.handle_event(mock_unknown_event)
        self.assertEqual(str(context.exception), f"Unsupported event type: {mock_unknown_event.event_type}")

        # Vérifie que ni dicom_service ni hl7_service n'ont été appelés
        self.mock_dicom_service.process_dicom_data.assert_not_called()
        self.mock_hl7_service.process_hl7_message.assert_not_called()
        self.mock_db_session.commit.assert_not_called()

if __name__ == '__main__':
    unittest.main()
