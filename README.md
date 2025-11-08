# ☁️ Mini Cloud d'Entraînement Local

Plateforme locale et modulaire pour le fine-tuning et l'évaluation de modèles de langage (LLM) dans un environnement privé.

## 🎯 Fonctionnalités

* ✅ **Authentification sécurisée** (JWT)
* 📊 **Gestion de datasets** (upload, liste, suppression)
* 🚀 **Fine-tuning avec LoRA/PEFT** (efficace en ressources)
* 📈 **Suivi d'expériences MLflow** (métriques temps réel)
* 🎨 **Interface Streamlit intuitive**
* 🐳 **Déploiement Docker complet**
* 💾 **Stockage local sécurisé**
* ⚡ **Support GPU optionnel**

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│              Frontend (Streamlit)                    │
│              Port 8501                               │
└──────────────────┬──────────────────────────────────┘
                   │ HTTP
┌──────────────────▼──────────────────────────────────┐
│              Backend (FastAPI)                       │
│              Port 8000                               │
│  ┌──────────────────────────────────────────────┐  │
│  │  Authentication │ Datasets │ Training │ API  │  │
│  └──────────────────────────────────────────────┘  │
└──────────────────┬──────────────────────────────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
┌───────▼────────┐   ┌────────▼────────┐
│  MLflow Server │   │  Storage        │
│  Port 5000     │   │  (Datasets,     │
│                │   │   Models,       │
└────────────────┘   │   Artifacts)    │
                     └─────────────────┘
```

## 🚀 Installation Rapide

### Prérequis

* Docker & Docker Compose
* 8GB RAM minimum
* GPU NVIDIA (optionnel, pour accélération)

### Démarrage

```bash
# 1. Cloner le projet
git clone <repo-url>
cd mini-cloud-training

# 2. Créer les répertoires de stockage
mkdir -p storage/{datasets,models,mlflow}

# 3. Copier et configurer .env
cp .env.example .env
# Éditer .env et changer SECRET_KEY

# 4. Lancer les services
docker-compose up -d

# 5. Vérifier les logs
docker-compose logs -f
```

### Accès aux services

* **Frontend Streamlit** : http://localhost:8501
* **Backend API** : http://localhost:8000
* **MLflow UI** : http://localhost:5000
* **Documentation API** : http://localhost:8000/docs

### Comptes de test

* **Admin** : `admin` / `admin123`
* **User** : `user` / `user123`

## 📖 Guide d'Utilisation

### 1. Upload d'un dataset

1. Connectez-vous à l'interface Streamlit
2. Allez dans **📊 Datasets**
3. Uploadez un fichier CSV, JSON ou TXT
4. Format attendu: colonne `text` pour le texte

**Exemple CSV:**

```csv
text
"Premier exemple de texte pour le fine-tuning"
"Deuxième exemple avec plus de contenu"
```

### 2. Lancer un entraînement

1. Allez dans **🚀 Entraînement**
2. Sélectionnez votre dataset
3. Choisissez un modèle de base (GPT-2, etc.)
4. Configurez les hyperparamètres:
   * Learning rate: `5e-5` (recommandé)
   * Époques: `3-5`
   * Batch size: `4-8`
5. Activez LoRA pour un entraînement efficace
6. Cliquez sur **🚀 Lancer l'entraînement**

### 3. Suivre les métriques

* Consultez **📈 Expériences** dans Streamlit
* Ou ouvrez MLflow: http://localhost:5000
* Visualisez loss, perplexité, etc.

### 4. Récupérer le modèle

Les modèles fine-tunés sont dans:

```
./storage/models/<job_id>_<model_name>/
```

## 🔧 Configuration Avancée

### Utiliser un GPU

Décommentez dans `docker-compose.yml`:

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: all
          capabilities: [gpu]
runtime: nvidia
```

### Changer les modèles disponibles

Éditez `frontend/app.py`, section `show_training()`:

```python
model_name = st.selectbox(
    "🤖 Modèle de base",
    options=[
        "gpt2",
        "gpt2-medium",
        "facebook/opt-125m",
        "votre-modele-custom"
    ]
)
```

### Ajouter une base de données PostgreSQL

Décommentez dans `docker-compose.yml`:

```yaml
postgres:
  image: postgres:15-alpine
  # ...
```

Puis modifiez `backend/app.py` pour utiliser SQLAlchemy.

## 📊 API Endpoints

### Authentification

* `POST /api/login` - Connexion
* `GET /api/me` - Utilisateur actuel

### Datasets

* `GET /api/datasets` - Liste des datasets
* `POST /api/datasets/upload` - Upload
* `DELETE /api/datasets/{name}` - Suppression

### Entraînement

* `POST /api/training/start` - Lancer
* `GET /api/training/status/{job_id}` - Status
* `GET /api/training/jobs` - Liste des jobs

### MLflow

* `GET /api/experiments` - Liste des expériences

### Modèles

* `GET /api/models` - Liste des modèles

## 🛠️ Développement

### Structure du projet

```
mini-cloud-training/
├── backend/
│   ├── app.py              # API FastAPI
│   ├── training.py         # Logique d'entraînement
│   ├── auth.py             # Authentification
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app.py              # Interface Streamlit
│   ├── requirements.txt
│   └── Dockerfile
├── mlflow/
│   └── Dockerfile
├── storage/                # Données persistantes
├── docker-compose.yml
└── .env
```

### Tests locaux (sans Docker)

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app:app --reload

# Frontend (autre terminal)
cd frontend
pip install -r requirements.txt
streamlit run app.py
```

## 🔐 Sécurité

⚠️ **IMPORTANT en production:**

1. **Changez SECRET_KEY** dans `.env`
2. **Utilisez bcrypt** pour les mots de passe
3. **Activez HTTPS** avec un reverse proxy
4. **Limitez l'accès réseau** (firewall)
5. **Utilisez PostgreSQL** au lieu de SQLite
6. **Backup réguliers** de `./storage/`

## 🐛 Troubleshooting

### Erreur "CUDA out of memory"

* Réduisez `batch_size` à 2 ou 1
* Utilisez un modèle plus petit (gpt2 vs gpt2-medium)
* Vérifiez `nvidia-smi` pour l'utilisation GPU

### Dataset non trouvé

* Vérifiez que le fichier est dans `./storage/datasets/`
* Format: CSV avec colonne `text`, JSON, ou TXT

### MLflow ne démarre pas

* Vérifiez les permissions sur `./storage/mlflow/`
* Logs: `docker-compose logs mlflow`

### Connexion refuse

* Attendez que tous les containers soient "healthy"
* Vérifiez: `docker-compose ps`

## 📈 Roadmap

* [ ] Support multi-utilisateurs avec base de données
* [ ] Intégration de plus de modèles (Llama, Mistral)
* [ ] API d'inférence pour les modèles fine-tunés
* [ ] Dashboard de monitoring (Grafana)
* [ ] Support de datasets Hugging Face directement
* [ ] Génération de rapports automatiques

## 🤝 Contribution

Les contributions sont les bienvenues ! Ouvrez une issue ou PR.

## 📄 Licence

MIT License - Libre d'utilisation et modification

## 👥 Auteurs

Développé dans le cadre d'un projet académique d'IA et cloud computing.

---

**🎓 Projet réalisé pour:** Master IA / Ingénierie Logicielle

**📅 Date:** 2024

**💡 Technologies:** Python, FastAPI, Streamlit, Transformers, MLflow, Docker
