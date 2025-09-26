"""
Ce module définit les modèles de base de données en utilisant SQLAlchemy.
"""

from sqlalchemy import  Integer, String, DateTime, ForeignKey, Text, UniqueConstraint,Float
from sqlalchemy.orm import relationship, declarative_base, Mapped, mapped_column
from sqlalchemy.sql import func
from typing import List, Optional, Dict, Any
from sqlalchemy.dialects.postgresql import JSON  # Importez JSON depuis sqlalchemy.dialects
from datetime import datetime, time, date 
from sqlalchemy import Time, Date  


Base = declarative_base()

# Modèles principaux
class Patient(Base):
    """
    Représente un patient dans le système.
    """

    __tablename__ = "patient"

    patient_id: Mapped[str] = mapped_column(String, primary_key=True, index=True, unique=True)
    ris_patient_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)  # ID RIS
    pacs_patient_id: Mapped[Optional[str]] = mapped_column(String, nullable=True) # ID PACS
    nom: Mapped[str] = mapped_column(String, nullable=False)
    dob: Mapped[DateTime] = mapped_column(DateTime, nullable=True)
    sexe: Mapped[str] = mapped_column(String, nullable=False)
    # Autres champs pertinents

    # Relations
    studies: Mapped[List["Study"]] = relationship(back_populates="patient")

    def __repr__(self):
        return f"<Patient(patient_id='{self.patient_id}', nom='{self.nom}')>"



class Study(Base):
    __tablename__ = "study"

    # Clé primaire interne
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # Identifiants métier
    study_instance_uid: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True)
    study_id: Mapped[Optional[str]] = mapped_column(String, index=True)  # (0020,0010)
    accession_number: Mapped[Optional[str]] = mapped_column(String, index=True)  # (0008,0050)
    created_at: Mapped[Optional[DateTime]] = mapped_column(DateTime, default=datetime.utcnow)

    # Attributs descriptifs de l'étude
    study_date: Mapped[Optional[DateTime]] = mapped_column(DateTime)  # (0008,0020)
    study_time: Mapped[Optional[Time]] = mapped_column(Time)         # (0008,0030) si besoin
    study_description: Mapped[Optional[str]] = mapped_column(Text)    # (0008,1030)
    referring_physician_name: Mapped[Optional[str]] = mapped_column(String) # (0008,0090)

    # Clé étrangère vers le Patient
    patient_id: Mapped[str] = mapped_column(String, ForeignKey("patient.patient_id"), nullable=False)

    # Relations
    patient: Mapped["Patient"] = relationship(back_populates="studies")
    series: Mapped[List["Series"]] = relationship(back_populates="study")

    __table_args__ = (
        UniqueConstraint("study_instance_uid", name="uq_study_uid"),
    )

    def __repr__(self):
        return f"<Study(study_instance_uid='{self.study_instance_uid}')>"

class Series(Base):
    __tablename__ = "series"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    series_instance_uid: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True) # (0020,000E)
    series_number: Mapped[Optional[int]] = mapped_column(Integer)  # (0020,0011)

    # Attributs critiques de la série
    modality: Mapped[Optional[str]] = mapped_column(String)  # (0008,0060) - CT, MR, etc.
    series_description: Mapped[Optional[str]] = mapped_column(Text) # (0008,103E)
    protocol_name: Mapped[Optional[str]] = mapped_column(String)    # (0018,1030)

    # Attributs techniques (souvent constants pour toute la série)
    body_part_examined: Mapped[Optional[str]] = mapped_column(String) # (0018,0015)
    slice_thickness: Mapped[Optional[Float]] = mapped_column(Float)   # (0018,0050)
    # ... Ajoutez d'autres tags techniques ici ...

    # Clé étrangère vers l'Study
    study_id: Mapped[int] = mapped_column(Integer, ForeignKey("study.id"), nullable=False)

    # Relations
    study: Mapped["Study"] = relationship(back_populates="series")
    instances: Mapped[List["Instance"]] = relationship(back_populates="series")

    __table_args__ = (
        UniqueConstraint("series_instance_uid", name="uq_series_uid"),
    )

    def __repr__(self):
        return f"<Series(series_instance_uid='{self.series_instance_uid}', modality='{self.modality}')>"

class Instance(Base):
    __tablename__ = "instance"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sop_instance_uid: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True) # (0008,0018)
    instance_number: Mapped[Optional[int]] = mapped_column(Integer)  # (0020,0013)

    # Chemin d'accès au fichier DICOM sur le stockage
    # C'EST ESSENTIEL : votre middleware sait ainsi où trouver le fichier original
    file_path: Mapped[str] = mapped_column(String, nullable=False, unique=True)

    # Attributs techniques spécifiques à l'image
    rows: Mapped[Optional[int]] = mapped_column(Integer)          # (0028,0010)
    columns: Mapped[Optional[int]] = mapped_column(Integer)       # (0028,0011)
    pixel_spacing: Mapped[Optional[str]] = mapped_column(String)  # (0028,0030) - Peut être stocké comme "0.9765625\0.9765625"
    image_position: Mapped[Optional[str]] = mapped_column(String) # (0020,0032) - "-123.4\ -456.7\789.0"
    image_orientation: Mapped[Optional[str]] = mapped_column(String) # (0020,0037)
    slice_location: Mapped[Optional[Float]] = mapped_column(Float)   # (0020,1041)
    window_center: Mapped[Optional[str]] = mapped_column(String)     # (0028,1050)
    window_width: Mapped[Optional[str]] = mapped_column(String)      # (0028,1051)
    rescale_intercept: Mapped[Optional[Float]] = mapped_column(Float) # (0028,1052)
    rescale_slope: Mapped[Optional[Float]] = mapped_column(Float)    # (0028,1053)
    # ... Ajoutez d'autres tags si nécessaire ...

    # Clé étrangère vers la Series
    series_id: Mapped[int] = mapped_column(Integer, ForeignKey("series.id"), nullable=False)

    # Relations
    series: Mapped["Series"] = relationship(back_populates="instances")
    
    __table_args__ = (
        UniqueConstraint("sop_instance_uid", name="uq_instance_uid"),
    )

    def __repr__(self):
        return f"<Instance(sop_instance_uid='{self.sop_instance_uid}', instance_number={self.instance_number})>"
        
                
class User(Base):
    """
    Représente un utilisateur du système (par exemple, un technicien, un radiologue).
    """

    __tablename__ = "user"

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    ris_user_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)  # ID RIS
    pacs_user_id: Mapped[Optional[str]] = mapped_column(String, nullable=True) # ID PACS
    nom: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    role: Mapped[str] = mapped_column(String, nullable=False)  # Par exemple, 'technicien', 'radiologue', 'administrateur'
    # Autres champs pertinents (par exemple, mot de passe, service)

    def __repr__(self):
        return f"<User(user_id={self.user_id}, nom='{self.nom}', role='{self.role}')>"


class Location(Base):
    """
    Représente un lieu (par exemple, un hôpital, une clinique, une salle d'examen).
    """

    __tablename__ = "location"

    location_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    ris_location_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)  # ID RIS
    pacs_location_id: Mapped[Optional[str]] = mapped_column(String, nullable=True) # ID PACS
    nom: Mapped[str] = mapped_column(String, nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False)  # Par exemple, 'Hôpital', 'Clinique', 'Salle d'examen'
    adresse: Mapped[str] = mapped_column(String, nullable=False)
    # Autres champs pertinents (par exemple, coordonnées GPS)

    def __repr__(self):
        return f"<Location(location_id={self.location_id}, nom='{self.nom}', type='{self.type}')>"


class ExamCode(Base):
    """
    Représente un code d'examen standardisé (par exemple, un code LOINC).
    """

    __tablename__ = "exam_code"
    exam_code_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    display_name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    def __repr__(self):
        return f"<ExamCode(code='{self.code}', display_name='{self.display_name}')>"


# Modèles de métadonnées
class Event(Base):
    """
    Représente un événement enregistré dans le système (par exemple, la réception d'un DICOM, d'un HL7).
    """

    __tablename__ = "event"

    event_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    event_type: Mapped[str] = mapped_column(String, nullable=False)  # Par exemple, 'DICOM_RECEIVED', 'HL7_MESSAGE_RECEIVED'
    description: Mapped[str] = mapped_column(Text, nullable=False)
    handler: Mapped[str] = mapped_column(String, nullable=False)  # Nom du gestionnaire qui a traité l'événement
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[Optional[DateTime]] = mapped_column(DateTime, onupdate=func.now())
    meta_data: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)  # Pour stocker des données supplémentaires spécifiques à l'événement

    def __repr__(self):
        return f"<Event(event_type='{self.event_type}', description='{self.description}')>"


class Lexicon(Base):
    """
    Représente une entrée dans un lexique de données (par exemple, un élément DICOM, un champ HL7).
    """

    __tablename__ = "lexicon"

    lexicon_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String, nullable=False, unique=True)  # Par exemple, un tag DICOM, un ID de champ HL7
    display_name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    standard: Mapped[str] = mapped_column(String, nullable=False)  # Par exemple, 'DICOM', 'HL7'
    version: Mapped[str] = mapped_column(String, nullable=False)  # Version du standard
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[Optional[DateTime]] = mapped_column(DateTime, onupdate=func.now())
    meta_data: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)  # Pour stocker des données supplémentaires

    def __repr__(self):
        return f"<Lexicon(code='{self.code}', display_name='{self.display_name}', standard='{self.standard}')>"

