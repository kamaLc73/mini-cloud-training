from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional, List
import os
import shutil
import jwt
from datetime import datetime, timedelta
import json
import mlflow
from training import start_training, get_training_status

app = FastAPI(title="Mini Cloud Training API")
security = HTTPBearer()

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-me")
DATASETS_DIR = "/storage/datasets"
MODELS_DIR = "/storage/models"

# Modèles Pydantic
class LoginRequest(BaseModel):
    username: str
    password: str

class TrainingConfig(BaseModel):
    dataset_name: str
    model_name: str = "gpt2"
    learning_rate: float = 5e-5
    num_epochs: int = 3
    batch_size: int = 4
    use_lora: bool = True
    lora_r: int = 8
    lora_alpha: int = 16
    experiment_name: str = "default"

class TrainingResponse(BaseModel):
    job_id: str
    status: str
    message: str

# Base de données simple (en production: SQLite/PostgreSQL)
USERS_DB = {
    "admin": "admin123",  # À remplacer par des hash bcrypt
    "user": "user123"
}

# Authentification
def create_token(username: str) -> str:
    payload = {
        "sub": username,
        "exp": datetime.utcnow() + timedelta(hours=24)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload["sub"]
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expiré")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token invalide")

# Routes d'authentification
@app.post("/api/login")
async def login(request: LoginRequest):
    if request.username in USERS_DB and USERS_DB[request.username] == request.password:
        token = create_token(request.username)
        return {"access_token": token, "token_type": "bearer"}
    raise HTTPException(status_code=401, detail="Identifiants incorrects")

@app.get("/api/me")
async def get_current_user(username: str = Depends(verify_token)):
    return {"username": username}

# Routes de gestion des datasets
@app.post("/api/datasets/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    username: str = Depends(verify_token)
):
    """Upload un dataset (CSV, JSON, TXT)"""
    try:
        dataset_path = os.path.join(DATASETS_DIR, file.filename)
        with open(dataset_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        
        return {
            "status": "success",
            "filename": file.filename,
            "size": os.path.getsize(dataset_path)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/datasets")
async def list_datasets(username: str = Depends(verify_token)):
    """Liste tous les datasets disponibles"""
    try:
        files = os.listdir(DATASETS_DIR)
        datasets = []
        for f in files:
            path = os.path.join(DATASETS_DIR, f)
            datasets.append({
                "name": f,
                "size": os.path.getsize(path),
                "modified": datetime.fromtimestamp(os.path.getmtime(path)).isoformat()
            })
        return datasets
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/datasets/{dataset_name}")
async def delete_dataset(dataset_name: str, username: str = Depends(verify_token)):
    """Supprime un dataset"""
    try:
        path = os.path.join(DATASETS_DIR, dataset_name)
        if os.path.exists(path):
            os.remove(path)
            return {"status": "deleted", "dataset": dataset_name}
        raise HTTPException(status_code=404, detail="Dataset non trouvé")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Routes d'entraînement
@app.post("/api/training/start", response_model=TrainingResponse)
async def launch_training(
    config: TrainingConfig,
    username: str = Depends(verify_token)
):
    """Lance un job d'entraînement"""
    try:
        job_id = start_training(config, username)
        return TrainingResponse(
            job_id=job_id,
            status="started",
            message=f"Entraînement lancé avec l'ID: {job_id}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/training/status/{job_id}")
async def get_job_status(job_id: str, username: str = Depends(verify_token)):
    """Récupère le status d'un job"""
    status = get_training_status(job_id)
    if not status:
        raise HTTPException(status_code=404, detail="Job non trouvé")
    return status

@app.get("/api/training/jobs")
async def list_jobs(username: str = Depends(verify_token)):
    """Liste tous les jobs d'entraînement"""
    # À implémenter avec une vraie DB
    return {"jobs": [], "message": "Feature à implémenter"}

# Routes MLflow
@app.get("/api/experiments")
async def list_experiments(username: str = Depends(verify_token)):
    """Liste les expériences MLflow"""
    try:
        mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000"))
        experiments = mlflow.search_experiments()
        return [
            {
                "experiment_id": exp.experiment_id,
                "name": exp.name,
                "artifact_location": exp.artifact_location
            }
            for exp in experiments
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Routes modèles
@app.get("/api/models")
async def list_models(username: str = Depends(verify_token)):
    """Liste les modèles fine-tunés"""
    try:
        models = []
        for model_dir in os.listdir(MODELS_DIR):
            path = os.path.join(MODELS_DIR, model_dir)
            if os.path.isdir(path):
                models.append({
                    "name": model_dir,
                    "created": datetime.fromtimestamp(os.path.getctime(path)).isoformat()
                })
        return models
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Health check
@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)