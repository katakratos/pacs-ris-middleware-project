"""
Tests unitaires pour les composants du dossier core/dicom.
"""

import unittest
from unittest.mock import MagicMock, patch
import pydicom
from pydicom.dataset import Dataset
from datetime import datetime

from core.dicom.utils import create_dicom_dataset, validate_dicom_dataset, get_dicom_element

class TestDicomUtils(unittest.TestCase):
    """
    Classe de test pour les fonctions utilitaires DICOM.
    """

    def test_create_dicom_dataset(self):
        """
        Teste la création d'un Dataset DICOM à partir d'un dictionnaire.
        """
        elements = {
            'PatientID': '12345',
            'PatientName': 'Doe^John',
            'StudyInstanceUID': '1.2.3.4.5',
            'SeriesInstanceUID': '6.7.8.9.10',
            'Image পরে UID': '11.12.13.14.15', # corrigé : suppression de l'erreur de typographie
            'AcquisitionDate': datetime(2024, 1, 20)
        }
        dataset = create_dicom_dataset(elements)

        self.assertIsInstance(dataset, Dataset)
        self.assertEqual(dataset.PatientID, '12345')
        self.assertEqual(dataset.PatientName, 'Doe^John')
        self.assertEqual(dataset.StudyInstanceUID, '1.2.3.4.5')
        self.assertEqual(dataset.SeriesInstanceUID, '6.7.8.9.10')
        self.assertEqual(dataset['Image পরে UID'], '11.12.13.14.15') # corrigé : correspondance avec la clé
        self.assertEqual(dataset.AcquisitionDate, '20240120')

    def test_create_dicom_dataset_with_invalid_element(self):
        """
        Teste la création d'un Dataset DICOM avec un élément invalide.
        """
        elements = {
            'InvalidElement': 'some value'
        }
        with self.assertRaises(Exception): # Utilisez Exception pour capturer l'exception générique
            create_dicom_dataset(elements)
    
    def test_validate_dicom_dataset(self):
        """a 
        Teste la validation d'un Dataset DICOM.
        """
        elements = {
            'PatientID': '12345',
            'PatientName': 'Doe^John',
            'StudyInstanceUID': '1.2.3.4.5',
        }
        dataset = create_dicom_dataset(elements)
        required_elements = ['PatientID', 'PatientName', 'StudyInstanceUID']
        self.assertTrue(validate_dicom_dataset(dataset, required_elements))

    def test_validate_dicom_dataset_missing_element(self):
        """
        Teste la validation d'un Dataset DICOM avec un élément manquant.
        """
        elements = {
            'PatientID': '12345',
            'PatientName': 'Doe^John',
        }
        dataset = create_dicom_dataset(elements)
        required_elements = ['PatientID', 'PatientName', 'StudyInstanceUID']
        self.assertFalse(validate_dicom_dataset(dataset, required_elements))

    def test_get_dicom_element(self):
        """
        Teste la récupération d'un élément DICOM à partir d'un Dataset.
        """
        elements = {
            'PatientID': '12345',
            'PatientName': 'Doe^John',
        }
        dataset = create_dicom_dataset(elements)
        patient_name = get_dicom_element(dataset, 'PatientName')
        self.assertEqual(patient_name, 'Doe^John')

    def test_get_dicom_element_not_found(self):
        """
        Teste la récupération d'un élément DICOM qui n'existe pas.
        """
        elements = {
            'PatientID': '12345',
            'PatientName': 'Doe^John',
        }
        dataset = create_dicom_dataset(elements)
        missing_element = get_dicom_element(dataset, 'NonExistentElement')
        self.assertIsNone(missing_element)


if __name__ == '__main__':
    unittest.main()
