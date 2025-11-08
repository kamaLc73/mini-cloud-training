#!/bin/bash

# Couleurs pour l'affichage
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonction d'affichage
print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Banner
echo -e "${BLUE}"
cat << "EOF"
╔═══════════════════════════════════════════════════════╗
║                                                       ║
║      Mini Cloud Training - Setup Script              ║
║      Plateforme d'Entraînement Local pour LLMs       ║
║                                                       ║
╚═══════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

# Vérification des prérequis
print_info "Vérification des prérequis..."

if ! command -v docker &> /dev/null; then
    print_error "Docker n'est pas installé. Installez Docker Desktop."
    exit 1
fi
print_success "Docker détecté"

if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose n'est pas installé."
    exit 1
fi
print_success "Docker Compose détecté"

# Création de la structure
print_info "Création de la structure du projet..."

mkdir -p backend
mkdir -p frontend/pages
mkdir -p mlflow
mkdir -p storage/datasets
mkdir -p storage/models
mkdir -p storage/mlflow
mkdir -p docs

print_success "Structure créée"

# Création des .gitkeep
touch storage/datasets/.gitkeep
touch storage/models/.gitkeep
touch storage/mlflow/.gitkeep

# Configuration de .env
print_info "Configuration de l'environnement..."

if [ ! -f .env ]; then
    cat > .env << 'EOF'
# Configuration Mini Cloud Training
SECRET_KEY=change-me-please-use-random-string-$(openssl rand -hex 32)
MLFLOW_TRACKING_URI=http://mlflow:5000
DEFAULT_MODEL=gpt2
DEFAULT_DATASET=wikitext
EOF
    print_success "Fichier .env créé"
    print_warning "N'oubliez pas de changer SECRET_KEY dans .env"
else
    print_warning ".env existe déjà, pas de modification"
fi

# Permissions
print_info "Configuration des permissions..."
chmod -R 777 storage/
print_success "Permissions configurées"

# Vérification des fichiers Python
print_info "Vérification des fichiers source..."

required_files=(
    "backend/app.py"
    "backend/training.py"
    "backend/auth.py"
    "backend/requirements.txt"
    "backend/Dockerfile"
    "frontend/app.py"
    "frontend/requirements.txt"
    "frontend/Dockerfile"
    "mlflow/Dockerfile"
    "docker-compose.yml"
)

missing_files=()
for file in "${required_files[@]}"; do
    if [ ! -f "$file" ]; then
        missing_files+=("$file")
    fi
done

if [ ${#missing_files[@]} -gt 0 ]; then
    print_warning "Fichiers manquants détectés:"
    for file in "${missing_files[@]}"; do
        echo "  - $file"
    done
    print_info "Veuillez copier ces fichiers depuis les artifacts fournis"
    
    read -p "Voulez-vous continuer quand même ? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    print_success "Tous les fichiers requis sont présents"
fi

# Build des images Docker (optionnel)
read -p "Voulez-vous builder les images Docker maintenant ? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_info "Build des images Docker..."
    docker-compose build
    print_success "Images buildées"
fi

# Démarrage des services (optionnel)
read -p "Voulez-vous démarrer les services maintenant ? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_info "Démarrage des services..."
    docker-compose up -d
    
    print_info "Attente du démarrage des services (30s)..."
    sleep 30
    
    print_success "Services démarrés!"
    
    # Vérification de la santé
    print_info "Vérification de la santé des services..."
    
    if curl -s http://localhost:8000/health > /dev/null; then
        print_success "Backend (API) : OK"
    else
        print_error "Backend (API) : ERREUR"
    fi
    
    if curl -s http://localhost:8501 > /dev/null; then
        print_success "Frontend (Streamlit) : OK"
    else
        print_warning "Frontend (Streamlit) : Démarrage en cours..."
    fi
    
    if curl -s http://localhost:5000 > /dev/null; then
        print_success "MLflow : OK"
    else
        print_warning "MLflow : Démarrage en cours..."
    fi
fi

# Résumé final
echo ""
echo -e "${GREEN}╔═══════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║              🎉 Installation Terminée ! 🎉            ║${NC}"
echo -e "${GREEN}╚═══════════════════════════════════════════════════════╝${NC}"
echo ""
print_info "Services disponibles:"
echo "  🌐 Frontend (Streamlit) : http://localhost:8501"
echo "  🔧 Backend (API)        : http://localhost:8000"
echo "  📚 API Documentation    : http://localhost:8000/docs"
echo "  📊 MLflow UI            : http://localhost:5000"
echo ""
print_info "Comptes de test:"
echo "  👤 admin / admin123"
echo "  👤 user / user123"
echo ""
print_info "Commandes utiles:"
echo "  docker-compose ps              # Voir l'état des services"
echo "  docker-compose logs -f         # Voir les logs"
echo "  docker-compose down            # Arrêter les services"
echo "  docker-compose up -d           # Redémarrer les services"
echo "  docker-compose restart backend # Redémarrer un service"
echo ""
print_warning "N'oubliez pas de:"
echo "  1. Éditer .env et changer SECRET_KEY"
echo "  2. Vérifier que tous les fichiers Python sont présents"
echo "  3. Tester l'upload d'un dataset"
echo ""
print_success "Projet prêt à l'emploi! Bon développement! 🚀"