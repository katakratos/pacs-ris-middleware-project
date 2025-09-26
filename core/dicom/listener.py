"""
Ce module gère l'écoute des connexions DICOM entrantes et la réception des données DICOM.
"""
import  logging
import os
import io

from typing import Any


from pynetdicom import VerificationPresentationContexts
from pynetdicom import AE, evt, AllStoragePresentationContexts
from config import default
from core.dicom.parser import parse_dicom_message
from core.dicom.sender import DicomSender
from core.mpm.mpm import MiddlewareProcessManager
from database.database import SessionLocal
from core.mpm.workflows import WorkflowManager
from core.metadata.events import EventService

logger = logging.getLogger(__name__)

def handle_echo(event):
    print("C-ECHO reçu")
    return 0x0000  # Success


def handle_store(event):
    """
    Gère la réception d'une requête C-STORE.
    """
    db_session = SessionLocal()
    event_service = EventService(db_session)
    try:
        ds = event.dataset
        ds.file_meta = event.file_meta

         # Sauvegarde du fichier reçu
        storage_root = os.getenv("DICOM_STORAGE_ROOT", "C:\\dicom_storage")
        dicom_file_path = os.path.join(storage_root, f"{ds.SOPInstanceUID}.dcm")
        os.makedirs(storage_root, exist_ok=True)  # Crée le dossier si besoin

        ds.save_as(dicom_file_path, enforce_file_format=False)
        # Trace l'événement ici
        event_service.create_event(
            event_type="DICOM_RECEIVED",
            description=f"Fichier DICOM reçu: {getattr(ds, 'SOPInstanceUID', 'inconnu')}",
            handler="dicom_listener",
            metadata={"PatientID": getattr(ds, 'PatientID', None)}
        )
        buffer = io.BytesIO()
        ds.save_as(buffer, enforce_file_format=False)
        dicom_bytes = buffer.getvalue()
        event.listener.mpm.process_dicom_event('C-STORE', ds, dicom_bytes=dicom_bytes)
    except Exception as e:
        event_service.create_event(
            event_type="DICOM_RECEIVE_ERROR",
            description=str(e),
            handler="dicom_listener",
            metadata={}
        )
        print(f"DICOM reçu : {getattr(ds, 'SOPInstanceUID', 'inconnu')}")
        logger.exception("Erreur lors du traitement dans le ListenerDicom ...")
        raise
    finally:
        db_session.close()
    return 0x0000  # Success


class DicomListener:
    """
    Écouteur DICOM qui reçoit et traite les données DICOM entrantes.
    """

    def __init__(self, port: int, mpm: Any, host :str= None):  # Type hint pour mpm
        """
        Initialise l'écouteur DICOM.

        Args:
            port: Le port sur lequel écouter les connexions DICOM.
            mpm:  Une instance du MiddlewareProcessManager pour traiter les données.
        """
        self.host = host or default.DICOM_HOST  # Utilise la config si host n'est pas fourni
        self.port = port
        self.mpm = mpm  # Référence au MiddlewareProcessManager

    

    def start(self):
        ae = AE(ae_title=default.DICOM_AE_TITLE)
        for context in AllStoragePresentationContexts:
            ae.add_supported_context(context.abstract_syntax)
        for context in VerificationPresentationContexts:  # Ajoute le support du C-ECHO
            ae.add_supported_context(context.abstract_syntax)
        handlers = [
            (evt.EVT_C_STORE, handle_store),
            (evt.EVT_C_ECHO, handle_echo)
        ]
        evt.Event.listener = self
        print(f"Démarrage de l'écouteur DICOM sur {self.host}:{self.port} (AE Title: {default.DICOM_AE_TITLE}) ...")
        ae.start_server((self.host, self.port), evt_handlers=handlers, block=True)



if __name__ == "__main__":
        # Importe la session SQLAlchemy de database.database.py
    
    db_session = SessionLocal()
    
    mpm = MiddlewareProcessManager(db_session)
    dicom_listener = DicomListener(port=default.DICOM_LISTENER_PORT, mpm=mpm)
    dicom_listener.start()
    
   
    

   