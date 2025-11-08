import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# Configuration
API_URL = "http://backend:8000"

# Configuration de la page
st.set_page_config(
    page_title="Mini Cloud Training",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Session state pour l'authentification
if 'token' not in st.session_state:
    st.session_state.token = None
if 'username' not in st.session_state:
    st.session_state.username = None

def make_request(method, endpoint, **kwargs):
    """Effectue une requête API avec le token"""
    headers = {}
    if st.session_state.token:
        headers['Authorization'] = f'Bearer {st.session_state.token}'
    
    url = f"{API_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, **kwargs)
        elif method == "POST":
            response = requests.post(url, headers=headers, **kwargs)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers, **kwargs)
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Erreur API: {str(e)}")
        return None

def login_page():
    """Page de connexion"""
    st.title("☁️ Mini Cloud Training Platform")
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.subheader("🔐 Connexion")
        
        with st.form("login_form"):
            username = st.text_input("Nom d'utilisateur", placeholder="admin")
            password = st.text_input("Mot de passe", type="password", placeholder="admin123")
            submit = st.form_submit_button("Se connecter", use_container_width=True)
            
            if submit:
                response = requests.post(
                    f"{API_URL}/api/login",
                    json={"username": username, "password": password}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    st.session_state.token = data['access_token']
                    st.session_state.username = username
                    st.success("✅ Connexion réussie!")
                    st.rerun()
                else:
                    st.error("❌ Identifiants incorrects")
        
        st.info("💡 **Comptes de test:**\n- admin / admin123\n- user / user123")

def main_app():
    """Application principale après connexion"""
    
    # Sidebar
    with st.sidebar:
        st.title("☁️ Mini Cloud")
        st.markdown(f"👤 **{st.session_state.username}**")
        st.markdown("---")
        
        page = st.radio(
            "Navigation",
            ["🏠 Accueil", "📊 Datasets", "🚀 Entraînement", "📈 Expériences", "🤖 Modèles"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        if st.button("🚪 Déconnexion", use_container_width=True):
            st.session_state.token = None
            st.session_state.username = None
            st.rerun()
    
    # Contenu principal
    if page == "🏠 Accueil":
        show_home()
    elif page == "📊 Datasets":
        show_datasets()
    elif page == "🚀 Entraînement":
        show_training()
    elif page == "📈 Expériences":
        show_experiments()
    elif page == "🤖 Modèles":
        show_models()

def show_home():
    """Page d'accueil"""
    st.title("🏠 Tableau de Bord")
    
    col1, col2, col3 = st.columns(3)
    
    # Statistiques
    datasets = make_request("GET", "/api/datasets")
    models = make_request("GET", "/api/models")
    experiments = make_request("GET", "/api/experiments")
    
    with col1:
        st.metric("📊 Datasets", len(datasets) if datasets else 0)
    with col2:
        st.metric("🤖 Modèles", len(models) if models else 0)
    with col3:
        st.metric("📈 Expériences", len(experiments) if experiments else 0)
    
    st.markdown("---")
    
    st.subheader("📋 Actions Rapides")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("➕ Uploader un dataset", use_container_width=True):
            st.switch_page("pages/1_datasets.py")
    with col2:
        if st.button("🚀 Lancer un entraînement", use_container_width=True):
            st.switch_page("pages/2_training.py")
    with col3:
        if st.button("📊 Voir MLflow", use_container_width=True):
            st.markdown("[Ouvrir MLflow](http://localhost:5000)", unsafe_allow_html=True)

def show_datasets():
    """Page de gestion des datasets"""
    st.title("📊 Gestion des Datasets")
    
    # Upload
    st.subheader("⬆️ Upload un nouveau dataset")
    uploaded_file = st.file_uploader(
        "Choisir un fichier (CSV, JSON, TXT)",
        type=['csv', 'json', 'txt']
    )
    
    if uploaded_file and st.button("📤 Uploader"):
        files = {'file': (uploaded_file.name, uploaded_file, uploaded_file.type)}
        response = make_request("POST", "/api/datasets/upload", files=files)
        
        if response:
            st.success(f"✅ Dataset '{uploaded_file.name}' uploadé avec succès!")
            st.rerun()
    
    st.markdown("---")
    
    # Liste des datasets
    st.subheader("📁 Datasets disponibles")
    datasets = make_request("GET", "/api/datasets")
    
    if datasets:
        df = pd.DataFrame(datasets)
        df['size'] = df['size'].apply(lambda x: f"{x / 1024:.2f} KB")
        df['modified'] = pd.to_datetime(df['modified']).dt.strftime('%Y-%m-%d %H:%M')
        
        for idx, row in df.iterrows():
            col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
            with col1:
                st.write(f"📄 **{row['name']}**")
            with col2:
                st.write(f"💾 {row['size']}")
            with col3:
                st.write(f"🕒 {row['modified']}")
            with col4:
                if st.button("🗑️", key=f"del_{row['name']}"):
                    response = make_request("DELETE", f"/api/datasets/{row['name']}")
                    if response:
                        st.success("✅ Supprimé!")
                        st.rerun()
    else:
        st.info("Aucun dataset disponible. Uploadez-en un !")

def show_training():
    """Page de configuration d'entraînement"""
    st.title("🚀 Lancer un Entraînement")
    
    datasets = make_request("GET", "/api/datasets")
    
    if not datasets:
        st.warning("⚠️ Aucun dataset disponible. Veuillez d'abord uploader un dataset.")
        return
    
    with st.form("training_form"):
        st.subheader("⚙️ Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            dataset_name = st.selectbox(
                "📊 Dataset",
                options=[d['name'] for d in datasets]
            )
            
            model_name = st.selectbox(
                "🤖 Modèle de base",
                options=["gpt2", "gpt2-medium", "distilgpt2", "EleutherAI/gpt-neo-125M"]
            )
            
            experiment_name = st.text_input(
                "📝 Nom de l'expérience",
                value=f"exp_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            )
        
        with col2:
            learning_rate = st.number_input(
                "📈 Learning Rate",
                min_value=1e-6,
                max_value=1e-3,
                value=5e-5,
                format="%.6f"
            )
            
            num_epochs = st.slider("🔄 Nombre d'époques", 1, 10, 3)
            batch_size = st.slider("📦 Batch Size", 1, 16, 4)
        
        st.markdown("---")
        st.subheader("🎯 LoRA (Parameter-Efficient Fine-Tuning)")
        
        use_lora = st.checkbox("✅ Activer LoRA", value=True)
        
        if use_lora:
            col1, col2 = st.columns(2)
            with col1:
                lora_r = st.slider("LoRA Rank (r)", 4, 64, 8)
            with col2:
                lora_alpha = st.slider("LoRA Alpha", 8, 128, 16)
        
        submitted = st.form_submit_button("🚀 Lancer l'entraînement", use_container_width=True)
        
        if submitted:
            config = {
                "dataset_name": dataset_name,
                "model_name": model_name,
                "learning_rate": learning_rate,
                "num_epochs": num_epochs,
                "batch_size": batch_size,
                "use_lora": use_lora,
                "lora_r": lora_r if use_lora else 8,
                "lora_alpha": lora_alpha if use_lora else 16,
                "experiment_name": experiment_name
            }
            
            with st.spinner("🔄 Lancement de l'entraînement..."):
                response = make_request("POST", "/api/training/start", json=config)
                
                if response:
                    st.success(f"✅ Entraînement lancé! Job ID: {response['job_id']}")
                    st.info("📊 Suivez les métriques en temps réel sur MLflow")

def show_experiments():
    """Page des expériences MLflow"""
    st.title("📈 Expériences MLflow")
    
    experiments = make_request("GET", "/api/experiments")
    
    if experiments:
        for exp in experiments:
            with st.expander(f"🧪 {exp['name']}"):
                st.write(f"**ID:** {exp['experiment_id']}")
                st.write(f"**Artifacts:** {exp['artifact_location']}")
    else:
        st.info("Aucune expérience disponible")
    
    st.markdown("---")
    st.subheader("🔗 MLflow UI")
    st.markdown("[Ouvrir l'interface MLflow](http://localhost:5000)")

def show_models():
    """Page des modèles"""
    st.title("🤖 Modèles Fine-Tunés")
    
    models = make_request("GET", "/api/models")
    
    if models:
        for model in models:
            with st.expander(f"🎯 {model['name']}"):
                st.write(f"**Créé le:** {model['created']}")
                st.code(f"Chemin: /storage/models/{model['name']}")
    else:
        st.info("Aucun modèle fine-tuné disponible")

# Point d'entrée principal
if st.session_state.token is None:
    login_page()
else:
    main_app()