"""
Tests unitaires pour les composants du dossier core/hl7.
"""

import unittest
from unittest.mock import MagicMock, patch
import hl7
from datetime import datetime

from core.hl7.utils import create_hl7_message, validate_hl7_message

class TestHl7Utils(unittest.TestCase):
    """
    Classe de test pour les fonctions utilitaires HL7.
    """

    def test_create_hl7_message(self):
        """
        Teste la création d'un message HL7 à partir de paramètres.
        """
        message_type = "ADT"
        trigger_event = "A01"
        sending_application = "MyApplication"
        sending_facility = "MyFacility"
        receiving_application = "TheirApplication"
        receiving_facility = "TheirFacility"
        segments = ["MSH", "PID", "PV1"]
        fields = {
            "PID-3": "12345",
            "PID-5": ["Doe", "John", "Q"],
            "PID-7": datetime(1990, 5, 15),
            "PV1-1": "O",
            "PV1-3": "MED1",
        }
        hl7_message = create_hl7_message(
            message_type,
            trigger_event,
            sending_application,
            sending_facility,
            receiving_application,
            receiving_facility,
            segments,
            fields
        )
        self.assertTrue(validate_hl7_message(hl7_message))
        self.assertIn("MSH|^~\&", hl7_message)
        self.assertIn("PID|", hl7_message)
        self.assertIn("PV1|", hl7_message)
        self.assertIn("PID-3|12345", 'PID-3 value incorrect')
        self.assertIn("PID-5|Doe^John^Q", 'PID-5 value incorrect')
        self.assertIn("PID-7|19900515000000.000000", 'PID-7 value incorrect')


    def test_create_hl7_message_missing_required_parameter(self):
        """
        Teste la création d'un message HL7 avec un paramètre requis manquant.
        """
        with self.assertRaises(ValueError):
            create_hl7_message(
                message_type="ADT",
                trigger_event="A01",
                sending_application="MyApplication",
                sending_facility="MyFacility",
                receiving_application="TheirApplication",
                receiving_facility="TheirFacility",
                segments=["MSH"],
                fields={},
                # Le paramètre 'message_type' est intentionnellement manquant
            )

    def test_validate_hl7_message(self):
        """
        Teste la validation d'un message HL7 valide.
        """
        valid_hl7_message = "MSH|^~\&|SendingApp|SendingFacility|ReceivingApp|ReceivingFacility|202401241200||ADT^A01|12345|P|2.5.1"
        self.assertTrue(validate_hl7_message(valid_hl7_message))

    def test_validate_hl7_message_invalid_format(self):
        """
        Teste la validation d'un message HL7 invalide (format incorrect).
        """
        invalid_hl7_message = "This is not a valid HL7 message"
        self.assertFalse(validate_hl7_message(invalid_hl7_message))

    def test_validate_hl7_message_missing_msh(self):
        """
        Teste la validation d'un message HL7 invalide (segment MSH manquant).
        """
        invalid_hl7_message = "|~\\&|SendingApp|SendingFacility|ReceivingApp|ReceivingFacility|202401241200||ADT^A01|12345|P|2.5.1"
        self.assertFalse(validate_hl7_message(invalid_hl7_message))



if __name__ == '__main__':
    unittest.main()
