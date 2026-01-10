# 📄 Système OCR Hybride - Extraction de Factures

Un système d'extraction intelligent d'informations de factures utilisant une approche hybride combinant OCR, Regex, NER (Named Entity Recognition) avec spaCy, et LLM (Large Language Model) via Ollama.

## 🎯 Description du Projet

Ce projet est un système d'extraction automatique d'informations depuis des images de factures. Il utilise une approche hybride multi-couches pour maximiser la précision de l'extraction :

1. **OCR (Optical Character Recognition)** : Extraction du texte depuis l'image avec EasyOCR
2. **Regex** : Extraction rapide de motifs structurés (numéros de facture, dates, montants)
3. **NER (Named Entity Recognition)** : Reconnaissance d'entités nommées avec un modèle spaCy entraîné personnalisé
4. **LLM** : Extraction contextuelle et intelligente avec le modèle Qwen2.5:3b via Ollama

Le système combine intelligemment les résultats de ces différentes méthodes selon une priorité métier définie pour fournir les informations les plus précises.

## ✨ Fonctionnalités

- 🔍 **Extraction OCR** : Reconnaissance de texte depuis des images de factures
- 📋 **Extraction multi-méthodes** : Regex, NER et LLM pour une extraction robuste
- 🤖 **Modèle NER personnalisé** : Modèle spaCy entraîné spécifiquement pour les factures
- 🧠 **IA contextuelle** : Utilisation d'un LLM (Qwen) pour une compréhension contextuelle
- 🚀 **API REST** : Interface FastAPI pour l'intégration facile
- 🎨 **Interface Web** : Application Streamlit pour une utilisation intuitive
- 🐳 **Containerisé** : Configuration Docker et Docker Compose pour un déploiement facile

## 🏗️ Architecture

```
┌─────────────────┐
│  Image Facture  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  EasyOCR (OCR)  │ ───► Texte extrait
└────────┬────────┘
         │
         ├──────────────────┬──────────────────┐
         ▼                  ▼                  ▼
  ┌──────────┐      ┌──────────────┐   ┌─────────────┐
  │  Regex   │      │ spaCy (NER)  │   │ LLM (Qwen)  │
  │ Extraction│     │  Modèle      │   │  Ollama     │
  └────┬─────┘      │  Personnalisé│   └──────┬──────┘
       │            └──────┬───────┘          │
       └───────────────────┴──────────────────┘
                          │
                          ▼
              ┌───────────────────────┐
              │  Fusion des Résultats │
              │  (Priorité Métier)    │
              └───────────┬───────────┘
                          │
                          ▼
              ┌───────────────────────┐
              │   Résultat Final JSON │
              └───────────────────────┘
```

## 🛠️ Technologies Utilisées

- **Python 3.10**
- **FastAPI** : Framework web moderne et rapide pour l'API REST
- **EasyOCR** : Moteur OCR pour l'extraction de texte
- **spaCy** : Framework NLP avec modèle NER personnalisé
- **Ollama** : Infrastructure pour exécuter des LLM localement
- **Qwen2.5:3b** : Modèle de langage léger pour l'extraction contextuelle
- **Streamlit** : Interface utilisateur web interactive
- **Pillow (PIL)** : Traitement d'images
- **NumPy** : Calculs numériques
- **Docker** : Containerisation

## 📦 Installation

### Prérequis

- Python 3.10 ou supérieur
- Docker et Docker Compose (optionnel mais recommandé)
- Ollama installé localement (si utilisation sans Docker)

### Installation Locale

1. **Cloner le dépôt** :
```bash
git clone https://github.com/bendhiamalak/UniversityOCRProject.git
cd UniversityOCRProject
```

2. **Créer un environnement virtuel** :
```bash
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
```

3. **Installer les dépendances** :
```bash
pip install -r requirements.txt
```

4. **Télécharger le modèle spaCy anglais** :
```bash
python -m spacy download en_core_web_sm
```

5. **Vérifier que le modèle spaCy personnalisé est présent** :
   - Le dossier `output/model-last/` doit contenir le modèle entraîné
   - Si le modèle n'est pas présent, vous devrez l'entraîner avec `prepare_data.py` puis entraîner le modèle

6. **Installer et configurer Ollama** (pour l'extraction LLM) :
```bash
# Télécharger Ollama depuis https://ollama.ai
# Puis télécharger le modèle Qwen
ollama pull qwen2.5:3b
```

### Installation avec Docker (Recommandé)

La méthode la plus simple pour déployer le projet est d'utiliser Docker Compose :

```bash
# Construire et lancer tous les services
docker-compose up -d

# Ou pour voir les logs en temps réel
docker-compose up
```

Cette commande va :
- Télécharger et configurer Ollama automatiquement
- Construire l'image Docker de l'API
- Lancer l'API FastAPI sur le port 8000
- Lancer l'interface Streamlit sur le port 8501 

## 🚀 Utilisation

### Avec l'API FastAPI

1. **Démarrer le serveur API** :

```bash
# En local
python api_hybride.py

# Ou avec uvicorn directement
uvicorn api_hybride:app --host 0.0.0.0 --port 8000 --reload
```

L'API sera accessible sur `http://localhost:8000`

2. **Documentation interactive de l'API** :
   - Swagger UI : `http://localhost:8000/docs`
   - ReDoc : `http://localhost:8000/redoc`

3. **Tester l'API avec curl** :

```bash
curl -X POST "http://localhost:8000/extract_hybrid" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@Facture.jpg"
```

4. **Exemple de réponse JSON** :

```json
{
  "status": "success",
  "text_preview": "Invoice No: 84652373 Date of issue: 02/23/2021 Supplier: Clark-Foster...",
  "final_result": {
    "invoice_number": "84652373",
    "invoice_date": "02/23/2021",
    "total": "150.00",
    "client_name": "John Doe",
    "seller_name": "Clark-Foster",
 
  }
}
```

### Avec l'Interface Web Streamlit

1. **Démarrer l'application Streamlit** :

```bash
streamlit run app.py
```

2. **Accéder à l'interface** :
   - Ouvrir votre navigateur à `http://localhost:8501`
   - Uploader une image de facture (PNG, JPG, JPEG)
   - Cliquer sur "Extraire les données"
   - Visualiser les résultats extraits

### Avec Docker Compose

Une fois les services lancés avec `docker-compose up` :

- **API FastAPI** : `http://localhost:8000`
- **Interface Streamlit** : `http://localhost:8501`
- **Ollama** : `http://localhost:11434`

## 📁 Structure du Projet

```
projetOCR/
│
├── api_hybride.py          # API FastAPI principale avec extraction hybride
├── app.py                  # Interface Streamlit pour l'utilisation web
├── inference.py            # Script de test du modèle spaCy
├── testOCR.py              # Script de test simple d'EasyOCR
├── prepare_data.py         # Script de préparation des données d'entraînement
│
├── output/                 # Modèles spaCy entraînés
│   ├── model-last/        # Dernière version du modèle
│   └── model-best/        # Meilleure version du modèle
│
├── config.cfg              # Configuration spaCy pour l'entraînement
├── train.spacy            # Données d'entraînement formatées
├── valid.spacy            # Données de validation formatées
│
├── requirements.txt        # Dépendances Python
├── Dockerfile             # Configuration Docker
├── docker-compose.yml     # Configuration Docker Compose
├── .dockerignore          # Fichiers à ignorer dans Docker
└── README.md              # Documentation du projet
```

## 🔧 Configuration

### Variables d'Environnement

Pour une utilisation avec Docker, vous pouvez configurer :

- `OLLAMA_HOST` : URL du serveur Ollama (par défaut: `http://ollama:11434` dans Docker)
- `API_URL` : URL de l'API pour Streamlit (par défaut: `http://127.0.0.1:8000/extract_hybrid`)

### Priorité d'Extraction

Le système utilise une priorité métier pour fusionner les résultats :

1. **Regex** (priorité la plus haute)
2. **NER spaCy** (si Regex ne trouve pas)
3. **LLM Qwen** (en dernier recours)

Ordre des champs extraits :
- `invoice_number`
- `invoice_date`
- `total`
- `client_name`
- `seller_name`


## 🧪 Tests

### Tester l'OCR seul

```bash
python testOCR.py
```

### Tester le modèle NER

```bash
python inference.py
```

### Tester l'API

```bash
# Avec curl
curl -X POST "http://localhost:8000/extract_hybrid" \
     -F "file=@Facture.jpg"

# Ou utiliser les outils de test intégrés dans FastAPI
# Aller sur http://localhost:8000/docs
```

## 📊 Entraînement du Modèle NER

Si vous souhaitez réentraîner le modèle spaCy :

1. **Préparer les données** :
```bash
python prepare_data.py
```

2. **Entraîner le modèle** (nécessite spaCy CLI) :
```bash
python -m spacy train config.cfg --output ./output --paths.train train.spacy --paths.dev valid.spacy
```

## 🐳 Commandes Docker Utiles

```bash
# Construire l'image
docker build -t ocr-api .

# Lancer un conteneur
docker run -p 8000:8000 ocr-api

# Voir les logs
docker-compose logs -f

# Arrêter les services
docker-compose down

# Reconstruire les images
docker-compose build --no-cache

# Nettoyer (supprimer volumes et images)
docker-compose down -v
```

## 🔍 Dépannage

### Problème : Le modèle spaCy n'est pas trouvé

**Solution** : Vérifiez que le dossier `output/model-last/` existe et contient les fichiers du modèle.

### Problème : Ollama ne répond pas

**Solution** : 
- Vérifiez que Ollama est installé et fonctionne : `ollama list`
- Pour Docker, attendez quelques secondes après `docker-compose up` pour que le modèle soit téléchargé
- Vérifiez les logs : `docker-compose logs ollama`

### Problème : EasyOCR ne fonctionne pas

**Solution** : 
- Vérifiez que les dépendances système sont installées (voir Dockerfile)
- Sur Linux, installez : `sudo apt-get install libgl1-mesa-glx libglib2.0-0`

### Problème : Port déjà utilisé

**Solution** : Modifiez les ports dans `docker-compose.yml` ou arrêtez le service qui utilise le port.

## 📝 API Endpoints

### POST `/extract_hybrid`

Extrait les informations d'une facture depuis une image.

**Paramètres** :
- `file` (form-data, required) : Fichier image (PNG, JPG, JPEG)

**Réponse** :
```json
{
  "status": "success",
  "text_preview": "Texte extrait (premiers 300 caractères)",
  "final_result": {
    "invoice_number": "...",
    "invoice_date": "...",
    "total": "...",
    "client_name": "...",
    "seller_name": "...",
  }
}
```


## 📚 Ressources

- [Documentation FastAPI](https://fastapi.tiangolo.com/)
- [Documentation spaCy](https://spacy.io/usage)
- [Documentation EasyOCR](https://github.com/JaidedAI/EasyOCR)
- [Documentation Ollama](https://github.com/ollama/ollama)

