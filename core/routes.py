from flask import Blueprint, abort
from http import HTTPStatus
from database.database import SessionLocal
from core.services import PatientService, StudyService, SeriesService, InstanceService
from flask import jsonify, request
from datetime import datetime
from flasgger import swag_from
import logging


logger = logging.getLogger(__name__)


bp = Blueprint('api', __name__, url_prefix='/api')  # Créez un Blueprint

def create_response(data=None, message="Opération réussie", status_code=HTTPStatus.OK):
    """
    Crée une réponse JSON uniforme.
    """
    response = {
        "message": message,
        "data": data,
        "status_code": status_code
    }
    return jsonify(response), status_code

@bp.route('/patients', methods=['GET', 'POST'])
@swag_from('api_docs/patients_get.yml', methods=['GET'])
@swag_from('api_docs/patients_post.yml', methods=['POST'])
def patients():
    """
    Gère les opérations sur les patients.
    GET: Récupère tous les patients.
    POST: Crée un nouveau patient.
    """
    session = SessionLocal()
    patient_service = PatientService(session)
    if request.method == 'GET':
       try:
        patients = patient_service.get_all_patients()
        patients_data = [{
            "patient_id": p.patient_id,
            "nom": p.nom,
            "dob": p.dob.isoformat() if p.dob else None,
            "sexe": p.sexe,
            "ris_patient_id": p.ris_patient_id,
            "pacs_patient_id": p.pacs_patient_id
        } for p in patients]
        session.close()
        return create_response(data=patients_data, message="Liste des patients récupérée avec succès")
       except Exception as e:
           session.rollback()
           session.close()
           logger.error(f"Erreur lors de la récupération des patients : {e}")
           return jsonify({"error": "Erreur lors de la récupération des patients"}), HTTPStatus.INTERNAL_SERVER_ERROR
    elif request.method == 'POST':
        try:
            data = request.get_json()
            # Ajoute les champs RIS/PACS à la validation si tu veux les rendre obligatoires
            # if not all(k in data for k in ('nom', 'dob', 'sexe')):
            #     return jsonify({"error": "Données de requête incomplètes"}), HTTPStatus.BAD_REQUEST
            dob = datetime.fromisoformat(data['dob'])
            # pacs_patient_id = data.get('patient_id')  # <- récupère la valeur envoyée

            nouveau_patient = patient_service.create_patient(
                nom=data['nom'],
                dob=dob,
                sexe=data['sexe'],
                ris_patient_id=data.get('ris_patient_id'),
                pacs_patient_id=data.get('patient_id')
            )
            return create_response(data={
                "patient_id": nouveau_patient.patient_id,
                "nom": nouveau_patient.nom,
                "dob": nouveau_patient.dob.isoformat() if nouveau_patient.dob else None,
                "sexe": nouveau_patient.sexe,
                "ris_patient_id": nouveau_patient.ris_patient_id,
                "pacs_patient_id": nouveau_patient.pacs_patient_id
            }, message="Patient créé avec succès", status_code=HTTPStatus.CREATED)
            
        except Exception as e:
            session.rollback()
            #    session.close()
            logger.error(f"Erreur lors de la création du patient : {e}")
            return jsonify({"error": "Erreur lors de la création du patient"}), HTTPStatus.INTERNAL_SERVER_ERROR
    else:
       session.close()
       abort(HTTPStatus.METHOD_NOT_ALLOWED)


@bp.route('/patients/<string:patient_id>', methods=['GET', 'PUT', 'DELETE'])
@swag_from('api_docs/patients_patient_id_get.yml', methods=['GET'])
@swag_from('api_docs/patients_patient_id_put.yml', methods=['PUT'])
@swag_from('api_docs/patients_patient_id_delete.yml', methods=['DELETE'])
def patient(patient_id):
    """
    Gère les opérations sur un patient spécifique.
    GET: Récupère un patient par ID.
    PUT: Met à jour un patient par ID.
    DELETE: Supprime un patient par ID.
    """
    session = SessionLocal()
    patient_service = PatientService(session)
    if request.method == 'GET':
       try:
           patient = patient_service.get_patient_by_id(patient_id)
           if patient:
               patient_data = {
                   "patient_id": patient.patient_id,
                   "nom": patient.nom,
                   "dob": patient.dob.isoformat() if patient.dob else None,
                   "sexe": patient.sexe,
                   "ris_patient_id": patient.ris_patient_id,
                   "pacs_patient_id": patient.pacs_patient_id
               }
               session.close()
               return create_response(data=patient_data, message="Patient récupéré avec succès")
           else:
               session.close()
               return jsonify({"error": "Patient pas trouvé"}), HTTPStatus.NOT_FOUND
       except Exception as e:
           session.rollback()
           session.close()
           logger.error(f"Erreur lors de la récupération du patient {patient_id}: {e}")
           return jsonify({"error": "Erreur lors de la récupération du patient"}), HTTPStatus.INTERNAL_SERVER_ERROR
    elif request.method == 'PUT':
       try:
           data = request.get_json()
           # Valider les données de la requête
           if not data:
               session.close()
               return jsonify({"error": "Aucune donnée de mise à jour fournie"}), HTTPStatus.BAD_REQUEST

           # Les mises à jour partielles sont autorisées, donc pas besoin de vérifier tous les champs
           nom = data.get('nom')
           dob_str = data.get('dob')
           sexe = data.get('sexe')

           dob = None
           if dob_str:
               try:
                   dob = datetime.fromisoformat(dob_str)
               except ValueError:
                   session.close()
                   return jsonify({"error": "Format date: YYYY-MM-DD requis"}), HTTPStatus.BAD_REQUEST

           patient_modifie = patient_service.update_patient(patient_id, nom=nom, dob=dob, sexe=sexe)
           if patient_modifie:
               session.commit()
               patient_data = {
                   "patient_id": patient_modifie.patient_id,
                   "nom": patient_modifie.nom,
                   "dob": patient_modifie.dob.isoformat()  if patient_modifie.dob else None,
                   "sexe": patient_modifie.sexe,
                   "ris_patient_id": patient_modifie.ris_patient_id,
                   "pacs_patient_id": patient_modifie.pacs_patient_id   
               }
               session.close()
               return create_response(data=patient_data, message="Patient mis à jour avec succès")
           else:
               session.close()
               return jsonify({"error": "Patient non trouvé"}), HTTPStatus.NOT_FOUND
       except Exception as e:
           session.rollback()
           session.close()
           logger.error(f"Erreur lors de la mise à jour du patient {patient_id}: {e}")
           return jsonify({"error": "Erreur lors de la mise à jour du patient"}), HTTPStatus.INTERNAL_SERVER_ERROR
    elif request.method == 'DELETE':
       try:
           supprime_avec_succes = patient_service.delete_patient(patient_id)
           if supprime_avec_succes:
               session.commit()
               session.close()
               return create_response(message="Patient supprimé avec succès", status_code=HTTPStatus.NO_CONTENT)
           else:
               session.close()
               return jsonify({"error": "Patient non trouvé"}), HTTPStatus.NOT_FOUND
       except Exception as e:
           session.rollback()
           session.close()
           logger.error(f"Erreur lors de la suppression du patient {patient_id}: {e}")
           return jsonify({"error": "Erreur lors de la suppression du patient"}), HTTPStatus.INTERNAL_SERVER_ERROR
    else:
       session.close()
       abort(HTTPStatus.METHOD_NOT_ALLOWED)

# @bp.route('/exams', methods=['GET', 'POST'])
# @swag_from('api_docs/exams_get.yml', methods=['GET'])
# @swag_from('api_docs/exams_post.yml', methods=['POST'])
# def exams():
#     """
#     Gère les opérations sur les examens.
#     GET: Récupère tous les examens.
#     POST: Crée un nouvel examen.
#     """
#     session = SessionLocal()
#     exam_service = ExamService(session)
#     if request.method == 'GET':
#        try:
#            exams = exam_service.get_all_exams()
#            exams_data = [{
#                 "exam_id": e.exam_id,
#                 "patient_id": e.patient_id,
#                 "exam_code": e.exam_code,
#                 "date": e.date.isoformat(),
#                 "ris_exam_code": e.ris_exam_code,
#                 "pacs_exam_code": e.pacs_exam_code,
#                 "study_instance_uid": e.study_instance_uid,
#                 "series_instance_uid": e.series_instance_uid
#                 } for e in exams]
#            session.close()
#            return create_response(data=exams_data, message="Liste des examens récupérée avec succès")
#        except Exception as e:
#            session.rollback()
#            session.close()
#            logger.error(f"Erreur lors de la récupération des examens : {e}")
#            return jsonify({"error": "Erreur lors de la récupération des examens"}), HTTPStatus.INTERNAL_SERVER_ERROR
#     elif request.method == 'POST':
#         try:
#             data = request.get_json()
#             date = datetime.fromisoformat(data['date'])
#             nouvel_examen = exam_service.create_exam(
#                 patient_id=data['patient_id'],
#                 exam_code=data['exam_code'],
#                 date=date,
#                 ris_exam_code=data.get('ris_exam_code'),
#                 pacs_exam_code=data.get('pacs_exam_code'),
#                 study_instance_uid=data.get('study_instance_uid'),
#                 series_instance_uid=data.get('series_instance_uid')
#             )
#             session.commit()
#             session.close()
#             return create_response(data={
#                 "exam_id": nouvel_examen.exam_id,
#                 "patient_id": nouvel_examen.patient_id,
#                 "exam_code": nouvel_examen.exam_code,
#                 "date": nouvel_examen.date.isoformat(),
#                 "ris_exam_code": nouvel_examen.ris_exam_code,
#                 "pacs_exam_code": nouvel_examen.pacs_exam_code,
#                 "study_instance_uid": nouvel_examen.study_instance_uid,
#                 "series_instance_uid": nouvel_examen.series_instance_uid
#             }, message="Examen créé avec succès", status_code=HTTPStatus.CREATED)
#         except Exception as e:
#             session.rollback()
#             session.close()
#             logger.error(f"Erreur lors de la création de l'examen : {e}")
#             return jsonify({"error": "Erreur lors de la création de l'examen"}), HTTPStatus.INTERNAL_SERVER_ERROR
#     else:
#        session.close()
#        abort(HTTPStatus.METHOD_NOT_ALLOWED)

# @bp.route('/exams/<int:exam_id>', methods=['GET', 'PUT', 'DELETE'])
# @swag_from('api_docs/exams_exam_id_get.yml', methods=['GET'])
# @swag_from('api_docs/exams_exam_id_put.yml', methods=['PUT'])
# @swag_from('api_docs/exams_exam_id_delete.yml', methods=['DELETE'])
# def exam(exam_id):
#     """
#     Gère les opérations sur un examen spécifique.
#     GET: Récupère un examen par ID.
#     PUT: Met à jour un examen par ID.
#     DELETE: Supprime un examen par ID.
#     """
#     session = SessionLocal()
#     exam_service = ExamService(session)
#     if request.method == 'GET':
#        try:
#            exam = exam_service.get_exam_by_id(exam_id)
#            if exam:
#                exam_data = {
#                    "exam_id": exam.exam_id,
#                    "patient_id": exam.patient_id,
#                    "exam_code": exam.exam_code,
#                    "date": exam.date.isoformat(),
#                    "ris_exam_code": exam.ris_exam_code,
#                    "pacs_exam_code": exam.pacs_exam_code,
#                    "study_instance_uid": exam.study_instance_uid,
#                    "series_instance_uid": exam.series_instance_uid
#                }
#                session.close()
#                return create_response(data=exam_data, message="Examen récupéré avec succès")
#            else:
#                session.close()
#                return jsonify({"error": "Examen pas trouvé"}), HTTPStatus.NOT_FOUND
#        except Exception as e:
#            session.rollback()
#            session.close()
#            logger.error(f"Erreur lors de la récupération de l'examen {exam_id}: {e}")
#            return jsonify({"error": "Erreur lors de la récupération de l'examen"}), HTTPStatus.INTERNAL_SERVER_ERROR
#     elif request.method == 'PUT':
#        try:
#            data = request.get_json()
#            # Valider les données de la requête
#            if not data:
#                session.close()
#                return jsonify({"error": "Aucune donnée de mise à jour fournie"}), HTTPStatus.BAD_REQUEST

#            # Les mises à jour partielles sont autorisées
#            patient_id = data.get('patient_id')
#            exam_code = data.get('exam_code')
#            date_str = data.get('date')
#            date = None
#            if date_str:
#                try:
#                    date = datetime.fromisoformat(date_str)
#                except ValueError:
#                    session.close()
#                    return jsonify({"error": "Format de date invalide (ISO 8601 attendu)"}), HTTPStatus.BAD_REQUEST

#            examen_modifie = exam_service.update_exam(exam_id, patient_id=patient_id, exam_code=exam_code, date=date)
#            if examen_modifie:
#                session.commit()
#                exam_data = {
#                    "exam_id": examen_modifie.exam_id,
#                    "patient_id": examen_modifie.patient_id,
#                    "exam_code": examen_modifie.exam_code,
#                    "date": examen_modifie.date.isoformat(),
#                    "ris_exam_code": examen_modifie.ris_exam_code,
#                    "pacs_exam_code": examen_modifie.pacs_exam_code,
#                    "study_instance_uid": examen_modifie.study_instance_uid,
#                    "series_instance_uid": examen_modifie.series_instance_uid
#                }
#                session.close()
#                return create_response(data=exam_data, message="Examen mis à jour avec succès")
#            else:
#                session.close()
#                return jsonify({"error": "Examen non trouvé"}), HTTPStatus.NOT_FOUND
#        except Exception as e:
#            session.rollback()
#            session.close()
#            logger.error(f"Erreur lors de la mise à jour de l'examen {exam_id}: {e}")
#            return jsonify({"error": "Erreur lors de la mise à jour de l'examen"}), HTTPStatus.INTERNAL_SERVER_ERROR
#     elif request.method == 'DELETE':
#        try:
#            supprime_avec_succes = exam_service.delete_exam(exam_id)
#            if supprime_avec_succes:
#                session.commit()
#                session.close()
#                return create_response(message="Examen supprimé avec succès", status_code=HTTPStatus.NO_CONTENT)
#            else:
#                session.close()
#                return jsonify({"error": "Examen non trouvé"}), HTTPStatus.NOT_FOUND
#        except Exception as e:
#            session.rollback()
#            session.close()
#            logger.error(f"Erreur lors de la suppression de l'examen {exam_id}: {e}")
#            return jsonify({"error": "Erreur lors de la suppression de l'examen"}), HTTPStatus.INTERNAL_SERVER_ERROR
#     else:
#        session.close()
#        abort(HTTPStatus.METHOD_NOT_ALLOWED)

# @bp.route('/patients/<string:patient_id>/exams', methods=['GET'])
# @swag_from('api_docs/patients_patient_id_exams_get.yml', methods=['GET'])
# def get_patient_exams(patient_id):
#     """
#     Récupère tous les examens pour un ID de patient donné.
#     """
#     session = SessionLocal()
#     exam_service = ExamService(session)
#     try:
#        exams = exam_service.get_exams_by_patient_id(patient_id)
#        exams_data = [{
#            "exam_id": exam.exam_id,
#            "patient_id": exam.patient_id,
#            "exam_code": exam.exam_code,
#            "date": exam.date.isoformat(),
#            "ris_exam_code": exam.ris_exam_code,
#            "pacs_exam_code": exam.pacs_exam_code,
#            "study_instance_uid": exam.study_instance_uid,
#            "series_instance_uid": exam.series_instance_uid
#        } for exam in exams]
#        session.close()
#        return create_response(data=exams_data, message=f"Examens du patient {patient_id} récupérés avec succès")
#     except Exception as e:
#        session.rollback()
#        session.close()
#        logger.error(f"Erreur lors de la récupération des examens du patient {patient_id}: {e}")
#        return jsonify({"error": "Erreur lors de la récupération des examens du patient"}), HTTPStatus.INTERNAL_SERVER_ERROR

# @bp.route('/exams/search', methods=['GET'])
# @swag_from('api_docs/exams_search_get.yml', methods=['GET'])
# def search_exams():
    """
    Recherche des examens en fonction de critères variables.
    """
    session = SessionLocal()
    exam_service = ExamService(session)
    try:
       # Récupère les paramètres de requête
       query_params = request.args.to_dict()

       # Convertit la date si elle est fournie
       if 'date' in query_params:
           try:
               query_params['date'] = datetime.fromisoformat(query_params['date'])
           except ValueError:
               session.close()
               return jsonify({"error": "Format de date invalide (ISO 8601 attendu)"}), HTTPStatus.BAD_REQUEST

       exams = exam_service.find_exams(**query_params)
       exams_data = [{
           "exam_id": exam.exam_id,
           "patient_id": exam.patient_id,
           "exam_code": exam.exam_code,
           "date": exam.date.isoformat(),
           "ris_exam_code": exam.ris_exam_code,
           "pacs_exam_code": exam.pacs_exam_code,
           "study_instance_uid": exam.study_instance_uid,
           "series_instance_uid": exam.series_instance_uid
       } for exam in exams]
       session.close()
       return create_response(data=exams_data, message="Examens trouvés avec succès")
    except Exception as e:
       session.rollback()
       session.close()
       logger.error(f"Erreur lors de la recherche d'examens : {e}")
       return jsonify({"error": "Erreur lors de la recherche d'examens"}), HTTPStatus.INTERNAL_SERVER_ERROR


@bp.route('/studies', methods=['GET', 'POST'])
@swag_from('api_docs/studies_get.yml', methods=['GET'])
@swag_from('api_docs/studies_post.yml', methods=['POST'])
def studies():
    """
    Gère les opérations sur les études.
    GET: Récupère toutes les études.
    POST: Crée une nouvelle étude.
    """
    session = SessionLocal()
    study_service = StudyService(session)  # Nouveau service
    if request.method == 'GET':
       try:
           studies = study_service.get_all_studies()
           studies_data = [{
                "study_id": s.id,
                "patient_id": s.patient_id,
                "study_instance_uid": s.study_instance_uid,
                "study_id": s.study_id,
                "accession_number": s.accession_number,
                "study_date": s.study_date.isoformat() if s.study_date else None,
                "study_description": s.study_description,
                "referring_physician_name": s.referring_physician_name,
                "created_at": s.created_at.isoformat() if s.created_at else None
                } for s in studies]
           session.close()
           return create_response(data=studies_data, message="Liste des études récupérée avec succès")
       except Exception as e:
           session.rollback()
           session.close()
           logger.error(f"Erreur lors de la récupération des études : {e}")
           return jsonify({"error": "Erreur lors de la récupération des études"}), HTTPStatus.INTERNAL_SERVER_ERROR
    elif request.method == 'POST':
        try:
            data = request.get_json()
            # Conversion de la date si nécessaire
            study_date = None
            if data.get('study_date'):
                study_date = datetime.fromisoformat(data['study_date'])
            
            nouvelle_etude = study_service.create_study(
                patient_id=data['patient_id'],
                study_instance_uid=data['study_instance_uid'],
                study_id=data.get('study_id'),
                accession_number=data.get('accession_number'),
                study_date=study_date,
                study_description=data.get('study_description'),
                referring_physician_name=data.get('referring_physician_name')
            )
            session.commit()
            session.close()
            return create_response(data={
                "study_id": nouvelle_etude.id,
                "patient_id": nouvelle_etude.patient_id,
                "study_instance_uid": nouvelle_etude.study_instance_uid,
                "study_id": nouvelle_etude.study_id,
                "accession_number": nouvelle_etude.accession_number,
                "study_date": nouvelle_etude.study_date.isoformat() if nouvelle_etude.study_date else None,
                "study_description": nouvelle_etude.study_description,
                "referring_physician_name": nouvelle_etude.referring_physician_name
            }, message="Étude créée avec succès", status_code=HTTPStatus.CREATED)
        except Exception as e:
            session.rollback()
            session.close()
            logger.error(f"Erreur lors de la création de l'étude : {e}")
            return jsonify({"error": "Erreur lors de la création de l'étude"}), HTTPStatus.INTERNAL_SERVER_ERROR
    else:
       session.close()
       abort(HTTPStatus.METHOD_NOT_ALLOWED)

@bp.route('/studies/<string:study_uid>', methods=['GET', 'PUT', 'DELETE'])
@swag_from('api_docs/studies_study_uid_get.yml', methods=['GET'])
@swag_from('api_docs/studies_study_uid_put.yml', methods=['PUT'])
@swag_from('api_docs/studies_study_uid_delete.yml', methods=['DELETE'])
def study(study_uid):
    """
    Gère les opérations sur une étude spécifique.
    GET: Récupère une étude par UID.
    PUT: Met à jour une étude par UID.
    DELETE: Supprime une étude par UID.
    """
    session = SessionLocal()
    study_service = StudyService(session)
    if request.method == 'GET':
       try:
           study = study_service.get_study_by_uid(study_uid)
           if study:
               study_data = {
                   "study_id": study.id,
                   "patient_id": study.patient_id,
                   "study_instance_uid": study.study_instance_uid,
                   "study_id": study.study_id,
                   "accession_number": study.accession_number,
                   "study_date": study.study_date.isoformat() if study.study_date else None,
                   "study_description": study.study_description,
                   "referring_physician_name": study.referring_physician_name,
                   "created_at": study.created_at.isoformat() if study.created_at else None,
                   "series_count": len(study.series)  # Nombre de séries associées
               }
               session.close()
               return create_response(data=study_data, message="Étude récupérée avec succès")
           else:
               session.close()
               return jsonify({"error": "Étude non trouvée"}), HTTPStatus.NOT_FOUND
       except Exception as e:
           session.rollback()
           session.close()
           logger.error(f"Erreur lors de la récupération de l'étude {study_uid}: {e}")
           return jsonify({"error": "Erreur lors de la récupération de l'étude"}), HTTPStatus.INTERNAL_SERVER_ERROR
    elif request.method == 'PUT':
       try:
           data = request.get_json()
           if not data:
               session.close()
               return jsonify({"error": "Aucune donnée de mise à jour fournie"}), HTTPStatus.BAD_REQUEST

           # Mise à jour partielle
           study_date = None
           if data.get('study_date'):
               try:
                   study_date = datetime.fromisoformat(data['study_date'])
               except ValueError:
                   session.close()
                   return jsonify({"error": "Format de date invalide (ISO 8601 attendu)"}), HTTPStatus.BAD_REQUEST

           etude_modifiee = study_service.update_study(
               study_uid, 
               study_id=data.get('study_id'),
               accession_number=data.get('accession_number'),
               study_date=study_date,
               study_description=data.get('study_description'),
               referring_physician_name=data.get('referring_physician_name')
           )
           if etude_modifiee:
               session.commit()
               study_data = {
                   "study_id": etude_modifiee.id,
                   "patient_id": etude_modifiee.patient_id,
                   "study_instance_uid": etude_modifiee.study_instance_uid,
                   "study_id": etude_modifiee.study_id,
                   "accession_number": etude_modifiee.accession_number,
                   "study_date": etude_modifiee.study_date.isoformat() if etude_modifiee.study_date else None,
                   "study_description": etude_modifiee.study_description,
                   "referring_physician_name": etude_modifiee.referring_physician_name
               }
               session.close()
               return create_response(data=study_data, message="Étude mise à jour avec succès")
           else:
               session.close()
               return jsonify({"error": "Étude non trouvée"}), HTTPStatus.NOT_FOUND
       except Exception as e:
           session.rollback()
           session.close()
           logger.error(f"Erreur lors de la mise à jour de l'étude {study_uid}: {e}")
           return jsonify({"error": "Erreur lors de la mise à jour de l'étude"}), HTTPStatus.INTERNAL_SERVER_ERROR
    elif request.method == 'DELETE':
       try:
           supprime_avec_succes = study_service.delete_study(study_uid)
           if supprime_avec_succes:
               session.commit()
               session.close()
               return create_response(message="Étude supprimée avec succès", status_code=HTTPStatus.NO_CONTENT)
           else:
               session.close()
               return jsonify({"error": "Étude non trouvée"}), HTTPStatus.NOT_FOUND
       except Exception as e:
           session.rollback()
           session.close()
           logger.error(f"Erreur lors de la suppression de l'étude {study_uid}: {e}")
           return jsonify({"error": "Erreur lors de la suppression de l'étude"}), HTTPStatus.INTERNAL_SERVER_ERROR
    else:
       session.close()
       abort(HTTPStatus.METHOD_NOT_ALLOWED)

@bp.route('/patients/<string:patient_id>/studies', methods=['GET'])
@swag_from('api_docs/patients_patient_id_studies_get.yml', methods=['GET'])
def get_patient_studies(patient_id):
    """
    Récupère toutes les études pour un ID de patient donné.
    """
    session = SessionLocal()
    study_service = StudyService(session)
    try:
       studies = study_service.get_studies_by_patient_id(patient_id)
       studies_data = [{
           "study_id": study.id,
           "patient_id": study.patient_id,
           "study_instance_uid": study.study_instance_uid,
           "study_id": study.study_id,
           "accession_number": study.accession_number,
           "study_date": study.study_date.isoformat() if study.study_date else None,
           "study_description": study.study_description,
           "referring_physician_name": study.referring_physician_name,
           "series_count": len(study.series),
           "instance_count": sum(len(series.instances) for series in study.series)
       } for study in studies]
       session.close()
       return create_response(data=studies_data, message=f"Études du patient {patient_id} récupérées avec succès")
    except Exception as e:
       session.rollback()
       session.close()
       logger.error(f"Erreur lors de la récupération des études du patient {patient_id}: {e}")
       return jsonify({"error": "Erreur lors de la récupération des études du patient"}), HTTPStatus.INTERNAL_SERVER_ERROR

@bp.route('/studies/search', methods=['GET'])
@swag_from('api_docs/studies_search_get.yml', methods=['GET'])
def search_studies():
    """
    Recherche des études en fonction de critères variables.
    """
    session = SessionLocal()
    study_service = StudyService(session)
    try:
       query_params = request.args.to_dict()

       # Conversion des dates
       if 'study_date' in query_params:
           try:
               query_params['study_date'] = datetime.fromisoformat(query_params['study_date'])
           except ValueError:
               session.close()
               return jsonify({"error": "Format de date invalide (ISO 8601 attendu)"}), HTTPStatus.BAD_REQUEST

       studies = study_service.find_studies(**query_params)
       studies_data = [{
           "study_id": study.id,
           "patient_id": study.patient_id,
           "study_instance_uid": study.study_instance_uid,
           "study_id": study.study_id,
           "accession_number": study.accession_number,
           "study_date": study.study_date.isoformat() if study.study_date else None,
           "study_description": study.study_description,
           "referring_physician_name": study.referring_physician_name,
           "series_count": len(study.series)
       } for study in studies]
       session.close()
       return create_response(data=studies_data, message="Études trouvées avec succès")
    except Exception as e:
       session.rollback()
       session.close()
       logger.error(f"Erreur lors de la recherche d'études : {e}")
       return jsonify({"error": "Erreur lors de la recherche d'études"}), HTTPStatus.INTERNAL_SERVER_ERROR

# Routes pour les séries
@bp.route('/studies/<string:study_uid>/series', methods=['GET'])
@swag_from('api_docs/studies_study_uid_series_get.yml')
def get_study_series(study_uid):
    """Récupère toutes les séries d'une étude"""
    session = SessionLocal()
    series_service = SeriesService(session)
    try:
        series_list = series_service.get_series_by_study_uid(study_uid)
        series_data = [{
            "series_id": s.id,
            "study_id": s.study_id,
            "series_instance_uid": s.series_instance_uid,
            "modality": s.modality,
            "series_number": s.series_number,
            "series_description": s.series_description,
            "protocol_name": s.protocol_name,
            "instance_count": len(s.instances)
        } for s in series_list]
        session.close()
        return create_response(data=series_data, message="Séries récupérées avec succès")
    except Exception as e:
        session.rollback()
        session.close()
        logger.error(f"Erreur lors de la récupération des séries: {e}")
        return jsonify({"error": "Erreur lors de la récupération des séries"}), HTTPStatus.INTERNAL_SERVER_ERROR

# Routes pour les instances
@bp.route('/series/<string:series_uid>/instances', methods=['GET'])
@swag_from('api_docs/series_series_uid_instances_get.yml')
def get_series_instances(series_uid):
    """Récupère toutes les instances d'une série"""
    session = SessionLocal()
    instance_service = InstanceService(session)
    try:
        instances = instance_service.get_instances_by_series_uid(series_uid)
        instances_data = [{
            "instance_id": i.id,
            "series_id": i.series_id,
            "sop_instance_uid": i.sop_instance_uid,
            "instance_number": i.instance_number,
            "file_path": i.file_path,
            "rows": i.rows,
            "columns": i.columns,
            "slice_location": i.slice_location
        } for i in instances]
        session.close()
        return create_response(data=instances_data, message="Instances récupérées avec succès")
    except Exception as e:
        session.rollback()
        session.close()
        logger.error(f"Erreur lors de la récupération des instances: {e}")
        return jsonify({"error": "Erreur lors de la récupération des instances"}), HTTPStatus.INTERNAL_SERVER_ERROR
