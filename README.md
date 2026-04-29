Présentation du Projet

PigData est une application web d'analyse de données en ligne conçue pour moderniser le suivi des élevages porcins. L'outil permet aux éleveurs de centraliser les mesures de croissance, d'analyser l'évolution du cheptel en temps réel et de gérer dynamiquement les appellations de races.
Contrairement aux solutions de gestion locales, PigData utilise une architecture distribuée s'appuyant sur le Cloud pour garantir la disponibilité des données sur n'importe quel appareil connecté à Internet.

🚀 Accès à l'Application En Ligne
L'application est officiellement déployée et accessible via l'URL personnalisée suivante :
👉 Lien Streamlit : https://pigdata-feussikenmognekloriandavis-24g2220.streamlit.app/ 

🛠️ Architecture Technique (Cloud-Native)
•	Interface (Frontend) : Streamlit (Python) pour une visualisation interactive et fluide des données.
•	Base de Données (Backend) : Supabase (PostgreSQL Cloud) assurant un stockage persistant et sécurisé.
•	Gestion de Version : Git & GitHub pour le suivi du code source et le déploiement continu (CI/CD).
•	Sécurité : Protection des identifiants via le système de Secrets cryptés de Streamlit Cloud.

💡 Fonctionnalités Majeures
•	Analyse de Données : Traitement en temps réel des informations de l'élevage.
•	Gestion des Races : Interface intuitive permettant d'ajouter des appellations personnalisées directement dans la base Cloud.
•	Mobilité : Solution entièrement "Cloud-based" accessible sans installation locale.

📂 Structure du Dépôt GitHub
•	app.py : Code source principal gérant la logique métier.
•	requirements.txt : Configuration des dépendances nécessaires au serveur.
•	.gitignore : Sécurisation du projet par l'exclusion des fichiers de configuration locaux.
