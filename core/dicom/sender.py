"""
Ce module gère l'envoi de requêtes DICOM (C-FIND, C-GET, etc.) aux PACS.
"""

import io
import pydicom
from pydicom.dataset import Dataset
import socket
import logging
from pydicom.dataset import Dataset
from pynetdicom import AE, StoragePresentationContexts
from pynetdicom.sop_class import StudyRootQueryRetrieveInformationModelFind
from typing import List, Dict, Tuple, Optional
from config import default

# Configurez le logging pour voir les messages de pynetdicom
logging.basicConfig(level=logging.INFO)

# Configuration du PACS depuis le fichier 'config/default.py'

PACS_AE_TITLE = default.DICOM_AE_TITLE  # AE Title du PACS
PACS_HOST = default.DICOM_HOST     # Adresse IP du PACS
PACS_PORT =  default.DICOM_LISTENER_PORT  # Port du PACS 


class DicomSender:
    """
    Client DICOM (SCU) pour envoyer des requêtes au PACS.
    """
    
    def __init__(self):
        self.ae = AE(ae_title=PACS_AE_TITLE)
        
        # Ajout du contexte de présentation pour la requête C-FIND
        self.ae.add_requested_context(StudyRootQueryRetrieveInformationModelFind)
        
        # Ajoutez des contextes de stockage si vous avez besoin d'envoyer des images
        # self.ae.add_supported_context(StoragePresentationContexts)
        print(f"DicomSender initialisé. AE Title: {PACS_AE_TITLE}")


    def send_order_to_pacs(self, order_data: dict) -> List[Dataset]:
        """
        Envoie une requête DICOM C-FIND au PACS pour vérifier ou informer d'un examen.
        
        Args:
            order_data: Dictionnaire contenant les informations de l'ordre (provenant du parser HL7).
        
        Returns:
            True si la requête a réussi, False sinon.
        """
        print("\nDicomSender: Tentative de connexion au PACS à {PACS_HOST}:{PACS_PORT}...")
        try:
            assoc = self.ae.associate(PACS_HOST, PACS_PORT, ae_title=PACS_AE_TITLE)
            
            results = []
            if assoc.is_established:
                print("DicomSender: Association DICOM établie avec succès.")
                
                # Création de l'identifiant C-FIND
                dataset = Dataset()
                dataset.PatientName = order_data.get('patient_name', '')
                dataset.PatientID = order_data.get('patient_id', '')
                dataset.AccessionNumber = order_data.get('accession_no', '')
                dataset.StudyDate = order_data.get('study_date', '')
                dataset.QueryRetrieveLevel = 'STUDY'
                
                # Envoi de la requête C-FIND
                responses = assoc.send_c_find(dataset, query_model='STUDY')
                
                print("DicomSender: Requête C-FIND envoyée. Traitement des réponses...")
                
                for status, identifier in responses:
                    print(f"DicomSender: Statut de réponse: {status.Status:04x}")
                    if status.Status == 0xFF00:  # Statut "Pending" (un résultat a été trouvé)
                        print("DicomSender: Résultat en attente trouvé.")
                        if identifier:
                            results.append(identifier)
                    elif status.Status == 0x0000: # Statut "Success" (fin des résultats)
                        print("DicomSender: Succès - Fin de la requête C-FIND.")
                        if identifier:
                            results.append(identifier)
                        break
                    else:
                        print(f"DicomSender: Erreur PACS - Statut : {status.Status:04x}")
                        break
                        
                assoc.release()
                print("DicomSender: Association DICOM relâchée.")
                
            else:
                print("DicomSender: Échec de l'association DICOM avec le PACS.")
            return results
                
        except Exception as e:
            print(f"DicomSender: Erreur lors de la communication DICOM : {e}")
            return False

if __name__ == '__main__':
    # Exemple d'utilisation du DicomSender
    sender = DicomSender()
    
    # Données simulées provenant du parser HL7
    mock_order_data = {
        'patient_id': '007',
        'patient_name': 'DOE^JOHN',
        'accession_no': 'TESTACC007',
        'study_date': '20231117'
    }
    
    found_exams = sender.send_order_to_pacs(mock_order_data)

    if found_exams:
        print(f"\nExamen(s) trouvé(s) dans le PACS : {len(found_exams)}")
        for exam in found_exams:
            print(f" - Acc. No: {exam.AccessionNumber}, Patient: {exam.PatientName}")
    else:
        print("\nAucun examen correspondant n'a été trouvé dans le PACS.")
