"""
Ce module gère l'écoute des connexions HL7 entrantes et la réception des messages HL7.
"""

import socket
import threading
from typing import Any, Optional  # Import Optional
import hl7
from config import default
from core.mpm.mpm import MiddlewareProcessManager
from database.database import SessionLocal

class Hl7Listener:
    """
    Écouteur HL7 qui reçoit et traite les messages HL7 entrants.
    """

    def __init__(self, port: int, mpm: Any):  # Type hint pour mpm
        """
        Initialise l'écouteur HL7.

        Args:
            port: Le port sur lequel écouter les connexions HL7.
            mpm:  Une instance du MiddlewareProcessManager pour traiter les messages.
        """
        self.port = port
        self.socket: Optional[socket.socket] = None # Change to Optional[socket.socket]
        self.mpm = mpm  # Référence au MiddlewareProcessManager
        self.running = False

    def start(self):
        """
        Démarre l'écouteur HL7 dans un thread séparé.
        """
        if self.running:
            return  # Prevent multiple starts
        self.running = True
        print(f"Démarrage de l'écouteur HL7 sur le port {self.port}...")
        thread = threading.Thread(target=self._run)
        thread.daemon = True  # Allow the program to exit even if the thread is running
        thread.start()

    def _run(self):
        """
        Méthode interne pour exécuter la boucle d'écoute du socket.
        """
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.socket.bind(('127.0.0.2', self.port))
            self.socket.listen(5)
            while self.running:
                conn, addr = self.socket.accept()
                thread = threading.Thread(target=self.handle_connection, args=(conn, addr))
                thread.daemon = True
                thread.start()
        except Exception as e:
            print(f"Erreur lors de l'écoute sur le port {self.port}: {e}")
        finally:
            self.stop() # Ensure socket is closed

    def stop(self):
        """
        Arrête l'écouteur HL7.
        """
        if self.socket:
            self.socket.close()
        self.running = False
        print("Écouteur HL7 arrêté.")

    def handle_connection(self, conn: socket.socket, addr: tuple):
        """
        Gère une connexion HL7 entrante.  Exécuté dans un thread séparé.

        Args:
            conn: L'objet socket de la connexion.
            addr: L'adresse du client.
        """
        print(f"Connexion HL7 établie avec {addr}")
        try:
            # Recevoir des données HL7 (via MLLP)
            data = b''
            while True:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                data += chunk
                if b'\x1c\x0d' in data:  # Fin de message MLLP
                    break

            message_string = data.decode('utf-8').replace('\x0b', '').replace('\x1c\x0d', '')
            print(f"Message HL7 reçu : {message_string}")
            # Analyser le message HL7
            try:
                message = hl7.parse(message_string)
            except hl7.exceptions.HL7Error as e:
                print(f"Erreur d'analyse HL7: {e}")
                self.send_nack_message(conn, message_string, str(e))
                return

            # Traiter le message HL7 à l'aide du MiddlewareProcessManager
            self.mpm.process_hl7_event(message)

            # Envoyer un accusé de réception (ACK)

        except Exception as e:
            print(f"Erreur lors de la gestion de la connexion HL7 : {e}")
            # Envoyer un accusé de réception négatif (NACK)
            self.send_nack_message(conn, message_string, str(e))
        finally:
            conn.close()

    def send_ack_message(self, conn: socket.socket, receiving_application: str, receiving_facility: str) -> None:
        """
        Construit et envoie un message HL7 ACK minimal.

        Args:
            conn: Le socket de la connexion.
            receiving_application:  Application réceptrice du message original.
            receiving_facility:   Etablissement récepteur du message original.
            original_message_type:  Type du message original (e.g., ADT^A01).
        """
        import datetime
        now = datetime.datetime.now()
        timestamp = now.strftime("%Y%m%d%H%M%S")
        ack = hl7.Message('ACK')
        ack.fields[0][0] = 'MSH'
        ack.fields[0][1] = r'^~\\&'
        ack.fields[0][3] = 'YOUR_APP'  # À remplacer
        ack.fields[0][4] = 'YOUR_FACILITY' # À remplacer
        ack.fields[0][5] = receiving_application
        ack.fields[0][6] = receiving_facility
        ack.fields[0][7] = timestamp
        ack.fields[0][9] = 'ACK'  # Message Type
        ack.fields[0][10] = '1'    # Message Control ID
        ack.fields[1][0] = 'MSA'
        ack.fields[1][1] = 'AA'  # AA = Application Accept
        ack.fields[1][2] = 'Message received successfully'

        conn.send(str(ack).encode('utf-8'))

    def send_nack_message(self, conn: socket.socket, original_message: str, error_message: str) -> None:
        """
        Construit et envoie un message HL7 NACK minimal.

        Args:
            conn: Le socket de la connexion.
            original_message:  le message HL7 original
            error_message: Le message d'erreur à inclure dans le NACK.
        """
        import datetime
        now = datetime.datetime.now()
        timestamp = now.strftime("%Y%m%d%H%M%S")
        nack = hl7.Message('NACK')
        nack.fields[0][0] = 'MSH'
        nack.fields[0][1] = r'^~\\&'
        nack.fields[0][3] = 'YOUR_APP'  # À remplacer
        nack.fields[0][4] = 'YOUR_FACILITY'  # À remplacer
        nack.fields[0][5] = 'Receiving Application'
        nack.fields[0][6] = 'Receiving Facility'
        nack.fields[0][7] = timestamp
        nack.fields[0][9] = 'NACK'  # Message Type
        nack.fields[0][10] = '1'  # Message Control ID
        nack.fields[1][0] = 'MSA'
        nack.fields[1][1] = 'AE'  # AE = Application Error
        nack.fields[1][2] = error_message
        nack.fields[1][3] = original_message[:20] #premier 20 character

        conn.send(str(nack).encode('utf-8'))



if __name__ == "__main__":
    # Pour tester, vous devrez mocker le MiddlewareProcessManager
    # class MockMPM:
    #     def process_hl7_event(self, message: Any):
    #         print(f"Mock MPM: Traitement du message HL7 : {message}")

    #     def process_dicom_event(self, event_type: str,  dataset: Any):
    #         print(f"Mock MPM: Traitement de l'événement DICOM {event_type}")
    #         print(dataset)

    # mock_mpm = MockMPM()
    # # Démarrer les écouteurs HL7 et DICOM dans des threads séparés
    # hl7_listener = Hl7Listener(port=2575, mpm=mock_mpm)

    # hl7_thread = threading.Thread(target=hl7_listener.start)

    # hl7_thread.start()

    # hl7_thread.join()

    db_session = SessionLocal()
    
    mpm = MiddlewareProcessManager(db_session)
    hl7_listener = Hl7Listener(port=default.HL7_LISTENER_PORT, mpm=mpm)
    hl7_listener.start()
