import streamlit as st
import requests
from datetime import datetime

# Configuration
API_URL = "http://backend:8000"

st.set_page_config(page_title="Training", page_icon="🚀", layout="wide")

def make_request(method, endpoint, **kwargs):
    """Effectue une requête API avec le token"""
    headers = {}
    if st.session_state.get('token'):
        headers['Authorization'] = f'Bearer {st.session_state.token}'
    
    url = f"{API_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, **kwargs)
        elif method == "POST":
            response = requests.post(url, headers=headers, **kwargs)
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Erreur API: {str(e)}")
        return None

# Vérification de l'authentification
if not st.session_state.get('token'):
    st.warning("⚠️ Veuillez vous connecter d'abord")
    st.stop()

st.title("🚀 Configuration d'Entraînement")

# Vérifier les datasets disponibles
datasets = make_request("GET", "/api/datasets")

if not datasets or len(datasets) == 0:
    st.warning("⚠️ Aucun dataset disponible. Veuillez d'abord uploader un dataset.")
    if st.button("📊 Aller à la page Datasets"):
        st.switch_page("pages/1_datasets.py")
    st.stop()

# Formulaire de configuration
with st.form("training_form"):
    st.subheader("⚙️ Configuration de l'Entraînement")
    
    # Onglets pour organiser les paramètres
    tab1, tab2, tab3 = st.tabs(["📊 Données", "🤖 Modèle", "⚡ Hyperparamètres"])
    
    with tab1:
        st.markdown("### Sélection des Données")
        dataset_name = st.selectbox(
            "📁 Dataset",
            options=[d['name'] for d in datasets],
            help="Choisissez le dataset à utiliser pour l'entraînement"
        )
        
        # Afficher les infos du dataset sélectionné
        selected_dataset = next(d for d in datasets if d['name'] == dataset_name)
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**Taille**: {selected_dataset['size'] / 1024:.2f} KB")
        with col2:
            st.info(f"**Modifié**: {selected_dataset['modified'][:10]}")
    
    with tab2:
        st.markdown("### Configuration du Modèle")
        
        model_name = st.selectbox(
            "🤖 Modèle de base",
            options=[
                "gpt2",
                "gpt2-medium",
                "distilgpt2",
                "EleutherAI/gpt-neo-125M"
            ],
            help="Modèle pré-entraîné à fine-tuner"
        )
        
        # Infos sur les modèles
        model_info = {
            "gpt2": "124M paramètres - Recommandé pour débuter",
            "gpt2-medium": "355M paramètres - Plus puissant mais plus lent",
            "distilgpt2": "82M paramètres - Version allégée et rapide",
            "EleutherAI/gpt-neo-125M": "125M paramètres - Alternative à GPT-2"
        }
        st.caption(f"ℹ️ {model_info.get(model_name, 'Modèle custom')}")
        
        st.markdown("---")
        
        st.markdown("### 🎯 LoRA (Parameter-Efficient Fine-Tuning)")
        use_lora = st.checkbox(
            "✅ Activer LoRA",
            value=True,
            help="LoRA permet un fine-tuning efficace avec moins de mémoire"
        )
        
        if use_lora:
            col1, col2 = st.columns(2)
            with col1:
                lora_r = st.slider(
                    "LoRA Rank (r)",
                    min_value=4,
                    max_value=64,
                    value=8,
                    step=4,
                    help="Rang de la décomposition LoRA (plus élevé = plus de capacité)"
                )
            with col2:
                lora_alpha = st.slider(
                    "LoRA Alpha",
                    min_value=8,
                    max_value=128,
                    value=16,
                    step=8,
                    help="Facteur de mise à l'échelle LoRA"
                )
            
            st.info(f"💡 Avec LoRA, seulement ~{(lora_r * 2) / 1000:.1f}% des paramètres seront entraînés")
    
    with tab3:
        st.markdown("### ⚙️ Hyperparamètres")
        
        col1, col2 = st.columns(2)
        
        with col1:
            learning_rate = st.number_input(
                "📈 Learning Rate",
                min_value=1e-6,
                max_value=1e-3,
                value=5e-5,
                format="%.6f",
                help="Taux d'apprentissage (5e-5 recommandé pour GPT-2)"
            )
            
            num_epochs = st.slider(
                "🔄 Nombre d'époques",
                min_value=1,
                max_value=10,
                value=3,
                help="Nombre de passages complets sur le dataset"
            )
        
        with col2:
            batch_size = st.slider(
                "📦 Batch Size",
                min_value=1,
                max_value=16,
                value=4,
                help="Nombre d'exemples par batch (réduire si erreur mémoire)"
            )
            
            experiment_name = st.text_input(
                "📝 Nom de l'expérience",
                value=f"exp_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                help="Nom pour identifier cette expérience dans MLflow"
            )
        
        st.markdown("---")
        
        # Estimation du temps
        st.markdown("### ⏱️ Estimation")
        estimated_time = num_epochs * 10  # Approximation simple
        st.info(f"🕒 Temps estimé: ~{estimated_time} minutes (dépend du GPU/CPU)")
    
    # Bouton de soumission
    st.markdown("---")
    submitted = st.form_submit_button(
        "🚀 Lancer l'Entraînement",
        type="primary",
        use_container_width=True
    )
    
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
        
        with st.spinner("🔄 Lancement de l'entraînement en cours..."):
            response = make_request("POST", "/api/training/start", json=config)
            
            if response:
                st.success(f"✅ Entraînement lancé avec succès!")
                st.balloons()
                
                st.markdown("---")
                st.subheader("📊 Informations du Job")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.code(f"Job ID: {response['job_id']}")
                with col2:
                    st.code(f"Status: {response['status']}")
                
                st.info("📈 Vous pouvez suivre les métriques en temps réel sur MLflow")
                
                # Liens rapides
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("📈 Ouvrir MLflow", use_container_width=True):
                        st.markdown("[MLflow UI](http://localhost:5000)")
                with col2:
                    if st.button("🔄 Voir les expériences", use_container_width=True):
                        st.switch_page("pages/3_experiments.py")

# Section historique (si disponible)
st.markdown("---")
st.subheader("📜 Historique des Entraînements")

jobs = make_request("GET", "/api/training/jobs")
if jobs and jobs.get('jobs'):
    for job in jobs['jobs']:
        with st.expander(f"Job {job['id']} - {job['status']}"):
            st.json(job)
else:
    st.info("Aucun entraînement lancé pour le moment")

# Aide
with st.sidebar:
    st.markdown("### 💡 Conseils")
    st.markdown("""
    **Pour débuter:**
    - Utilisez GPT-2 avec LoRA
    - Batch size = 4
    - 3 époques suffisent
    
    **Si erreur mémoire:**
    - Réduisez batch_size à 2 ou 1
    - Utilisez distilgpt2
    - Activez LoRA
    
    **Pour de meilleurs résultats:**
    - Plus de données > Plus d'époques
    - Surveillez la loss dans MLflow
    - Testez différents learning rates
    """)