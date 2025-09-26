# Utiliser une image de base Python
FROM python:3.9-slim-buster

# Définir le répertoire de travail dans le conteneur
WORKDIR /app

# Copier les dépendances du projet
COPY requirements.txt .

# Installer les dépendances
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code source de l'application
COPY . .

# Exposer le port sur lequel l'application s'exécute
EXPOSE 5000

# Définir la commande à exécuter lors du lancement du conteneur
CMD ["flask", "run", "--host=0.0.0.0", "--port=5000"]
