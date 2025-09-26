# Middleware MRIMS

## Description

Ce projet est un middleware conçu pour faciliter l'échange de données entre divers systèmes d'information de santé (SIH), en particulier dans le contexte de la gestion des informations de radiologie médicale (MRIMS). Il vise à assurer une communication fluide et fiable entre les systèmes utilisant les normes DICOM et HL7.

## Fonctionnalités principales

- **Gestion des données patient :** Permet de créer, lire, mettre à jour et supprimer des informations sur les patients.
- **Gestion des examens :** Permet de créer, lire, mettre à jour et supprimer des informations sur les examens médicaux.
- **Communication DICOM :** Prend en charge l'envoi et la réception de données DICOM, y compris les opérations C-STORE, C-FIND et C-GET.
- **Communication HL7 :** Prend en charge l'envoi et la réception de messages HL7, en particulier les messages ADT pour l'admission, la sortie et le transfert de patients.
- **Validation des données :** Assure la validation des données DICOM et HL7 pour garantir l'intégrité et la conformité.
- **Journalisation :** Fournit une journalisation complète des événements et des erreurs.
- **Configuration :** Permet une configuration flexible via des fichiers de configuration.
- **Extensibilité :** Conçu pour être extensible et prendre en charge de nouveaux types de messages et de normes.

## Architecture

Le middleware est conçu selon une architecture modulaire, avec les composants principaux suivants :

- **Noyau :** Contient la logique métier principale, y compris les services de gestion des données et la communication avec les systèmes DICOM et HL7.
- **Base de données :** Utilise une base de données pour stocker les données patient, les informations sur les examens et les métadonnées.
- **API :** Fournit une API RESTful pour l'accès et l'intégration avec d'autres systèmes.
- **Gestionnaire de processus du middleware (MPM) :** Orchestre le flux de données et gère le traitement des événements.

## Installation

Pour installer et configurer le middleware, veuillez suivre les étapes suivantes :

1.  **Prérequis :**
    - Python 3.9+
    - PostgreSQL 13+
    - Redis 6+
    - Docker (facultatif, pour l'exécution conteneurisée)
2.  **Cloner le dépôt :**
    ```
    git clone [https://github.com/your-username/mrims-middleware.git](https://github.com/your-username/mrims-middleware.git)
    cd mrims-middleware
    ```
3.  **Créer un environnement virtuel :**
    ```
    python3 -m venv nom_env
    source nom_env/bin/activate sur Linux 
    nom_env\Scripts\activate sur window 
    
    La commande pour désactiver l'environnement virtuel sur n'importe quel système est:
     deactivate
    ```
4.  **Installer les dépendances :**
    ```
    pip install -r requirements.txt
    ```
5.  **Configurer la base de données :**

    - Copier le fichier de configuration par défaut :
      ```
      cp config/default.py config/development.py
      ```
    - Modifier `config/development.py` pour correspondre à votre configuration de base de données PostgreSQL.
    - Exécuter les migrations de la base de données :
      ```
       alembic upgrade head
      ```
      -vous devez générer un script de migration. Alembic comparera vos modèles à l'état actuel de la base de données (qui est probablement vide) et générera le code SQL nécessaire pour créer les tables.

    ```
      alembic revision --autogenerate -m "Create tables"
    ```
      

6.  **Configurer l'application :**
    - Ajuster les paramètres de configuration dans `config/development.py` au besoin.
7.  **Exécuter l'application :**
    ```
    flask run --host=0.0.0.0 --port=5000
    ```

## Utilisation

Le middleware fournit une API RESTful pour interagir avec les données et les services. Veuillez consulter la documentation de l'API pour plus d'informations sur les points de terminaison et les formats de requête.

## Tests

Pour exécuter les tests, utilisez la commande suivante :

pytest

## Licence

Ce projet est sous licence [Licence MIT](LICENSE).

## Contributions

Les contributions sont les bienvenues ! Veuillez consulter les directives de contribution pour plus d'informations.

## Auteurs

- Votre Nom
- Autres contributeurs

## Remerciements

- Ce projet a été développé avec le soutien de...
- Nous remercions également les bibliothèques et outils open source suivants...
