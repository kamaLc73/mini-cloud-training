import streamlit as st
import requests
import pandas as pd

# Configuration
API_URL = "http://backend:8000"
MLFLOW_URL = "http://localhost:5000"

st.set_page_config(page_title="Experiments", page_icon="📈", layout="wide")

def make_request(method, endpoint, **kwargs):
    """Effectue une requête API avec le token"""
    headers = {}
    if st.session_state.get('token'):
        headers['Authorization'] = f'Bearer {st.session_state.token}'
    
    url = f"{API_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, **kwargs)
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Erreur API: {str(e)}")
        return None

# Vérification de l'authentification
if not st.session_state.get('token'):
    st.warning("⚠️ Veuillez vous connecter d'abord")
    st.stop()

st.title("📈 Expériences MLflow")

# Bouton pour ouvrir MLflow
col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    st.markdown(f"### 🔗 [Ouvrir l'Interface MLflow]({MLFLOW_URL})")
with col2:
    if st.button("🔄 Rafraîchir", use_container_width=True):
        st.rerun()
with col3:
    if st.button("📊 Voir Modèles", use_container_width=True):
        st.switch_page("app.py")

st.markdown("---")

# Récupération des expériences
experiments = make_request("GET", "/api/experiments")

if experiments and len(experiments) > 0:
    st.subheader(f"🧪 {len(experiments)} Expérience(s) Disponible(s)")
    
    # Affichage des expériences
    for exp in experiments:
        with st.expander(
            f"📊 {exp['name']} (ID: {exp['experiment_id']})",
            expanded=(exp['name'] != 'Default')
        ):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Informations:**")
                st.code(f"ID: {exp['experiment_id']}")
                st.code(f"Nom: {exp['name']}")
            
            with col2:
                st.markdown("**Artifacts:**")
                st.caption(exp['artifact_location'])
            
            # Lien direct vers l'expérience
            st.markdown(
                f"[📊 Voir dans MLflow]({MLFLOW_URL}/#/experiments/{exp['experiment_id']})"
            )
    
    st.markdown("---")
    
    # Section statistiques
    st.subheader("📊 Statistiques Globales")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Expériences", len(experiments))
    
    with col2:
        # Compter les expériences actives (non-default)
        active_exp = sum(1 for exp in experiments if exp['name'] != 'Default')
        st.metric("Expériences Actives", active_exp)
    
    with col3:
        st.metric("Runs Totaux", "N/A")
        st.caption("Voir MLflow pour détails")

else:
    st.info("📭 Aucune expérience disponible pour le moment")
    
    st.markdown("### 🚀 Lancez votre premier entraînement!")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Étapes:**
        1. Uploadez un dataset
        2. Configurez les paramètres
        3. Lancez l'entraînement
        4. Suivez les métriques ici
        """)
    
    with col2:
        if st.button("🚀 Aller à l'Entraînement", use_container_width=True, type="primary"):
            st.switch_page("pages/2_training.py")

# Section aide MLflow
st.markdown("---")
st.subheader("💡 Guide MLflow")

with st.expander("📖 Comment utiliser MLflow ?"):
    st.markdown("""
    ### Fonctionnalités principales:
    
    **1. Comparaison de Runs**
    - Comparez plusieurs entraînements côte à côte
    - Visualisez les courbes de loss
    - Analysez l'impact des hyperparamètres
    
    **2. Métriques en Temps Réel**
    - Loss d'entraînement
    - Loss de validation
    - Perplexité
    - Learning rate
    
    **3. Artifacts**
    - Modèles sauvegardés
    - Checkpoints
    - Fichiers de configuration
    
    **4. Recherche et Filtres**
    - Filtrer par métrique
    - Trier les runs
    - Rechercher par nom
    
    ### 🔗 Liens Utiles:
    - [Documentation MLflow](https://mlflow.org/docs/latest/index.html)
    - [Tracking API](https://mlflow.org/docs/latest/tracking.html)
    """)

with st.expander("🎯 Métriques Importantes"):
    st.markdown("""
    ### Métriques à surveiller:
    
    **Train Loss**
    - Doit diminuer progressivement
    - Si stagne: augmentez learning rate
    - Si oscille: réduisez learning rate
    
    **Eval Loss**
    - Compare avec train loss
    - Gap important = overfitting
    - Utilisez plus de données ou régularisation
    
    **Perplexité**
    - Mesure de la "surprise" du modèle
    - Plus bas = meilleur
    - Typique: 10-50 pour bon fine-tuning
    
    **Learning Rate**
    - Schedule visible dans MLflow
    - Warmup puis décroissance normale
    """)

# Modèles disponibles
st.markdown("---")
st.subheader("🤖 Modèles Fine-Tunés")

models = make_request("GET", "/api/models")

if models and len(models) > 0:
    df = pd.DataFrame(models)
    df['created'] = pd.to_datetime(df['created'])
    df = df.sort_values('created', ascending=False)
    
    st.dataframe(
        df,
        column_config={
            "name": "Nom du Modèle",
            "created": st.column_config.DatetimeColumn(
                "Date de Création",
                format="DD/MM/YYYY HH:mm"
            )
        },
        use_container_width=True,
        hide_index=True
    )
    
    st.caption(f"📁 Modèles stockés dans: `/storage/models/`")
else:
    st.info("Aucun modèle fine-tuné disponible")