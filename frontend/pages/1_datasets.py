import streamlit as st
import requests
import pandas as pd

# Configuration
API_URL = "http://backend:8000"

st.set_page_config(page_title="Datasets", page_icon="📊", layout="wide")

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
        elif method == "DELETE":
            response = requests.delete(url, headers=headers, **kwargs)
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Erreur API: {str(e)}")
        return None

# Vérification de l'authentification
if not st.session_state.get('token'):
    st.warning("⚠️ Veuillez vous connecter d'abord")
    st.stop()

st.title("📊 Gestion des Datasets")

# Section Upload
st.subheader("⬆️ Upload un nouveau dataset")

col1, col2 = st.columns([3, 1])

with col1:
    uploaded_file = st.file_uploader(
        "Choisir un fichier (CSV, JSON, TXT)",
        type=['csv', 'json', 'txt'],
        help="Format CSV: doit contenir une colonne 'text'"
    )

with col2:
    st.markdown("### 📝 Formats")
    st.markdown("""
    **CSV**: colonne `text`
    **JSON**: `{"text": "..."}`
    **TXT**: une ligne = un exemple
    """)

if uploaded_file:
    if st.button("📤 Uploader le dataset", type="primary", use_container_width=True):
        with st.spinner("Upload en cours..."):
            files = {'file': (uploaded_file.name, uploaded_file, uploaded_file.type)}
            response = make_request("POST", "/api/datasets/upload", files=files)
            
            if response:
                st.success(f"✅ Dataset '{uploaded_file.name}' uploadé avec succès!")
                st.balloons()
                st.rerun()

st.markdown("---")

# Section Liste
st.subheader("📁 Datasets disponibles")

datasets = make_request("GET", "/api/datasets")

if datasets:
    # Affichage en colonnes
    for idx, dataset in enumerate(datasets):
        with st.container():
            col1, col2, col3, col4 = st.columns([4, 2, 2, 1])
            
            with col1:
                st.markdown(f"### 📄 {dataset['name']}")
            
            with col2:
                size_kb = dataset['size'] / 1024
                if size_kb < 1024:
                    st.metric("Taille", f"{size_kb:.2f} KB")
                else:
                    st.metric("Taille", f"{size_kb/1024:.2f} MB")
            
            with col3:
                modified = pd.to_datetime(dataset['modified'])
                st.metric("Modifié", modified.strftime('%Y-%m-%d'))
            
            with col4:
                if st.button("🗑️", key=f"del_{idx}", help="Supprimer ce dataset"):
                    response = make_request("DELETE", f"/api/datasets/{dataset['name']}")
                    if response:
                        st.success("✅ Dataset supprimé!")
                        st.rerun()
        
        st.markdown("---")
    
    # Statistiques
    st.subheader("📊 Statistiques")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total datasets", len(datasets))
    
    with col2:
        total_size = sum(d['size'] for d in datasets)
        st.metric("Espace total", f"{total_size / (1024*1024):.2f} MB")
    
    with col3:
        avg_size = total_size / len(datasets)
        st.metric("Taille moyenne", f"{avg_size / 1024:.2f} KB")

else:
    st.info("📭 Aucun dataset disponible. Uploadez-en un pour commencer!")
    
    # Exemple de format
    st.subheader("💡 Exemple de fichier CSV")
    example_df = pd.DataFrame({
        'text': [
            "Premier exemple de texte pour le fine-tuning",
            "Deuxième exemple avec plus de contenu",
            "Troisième exemple pour l'entraînement du modèle"
        ]
    })
    st.dataframe(example_df, use_container_width=True)
    
    # Bouton pour télécharger l'exemple
    csv = example_df.to_csv(index=False)
    st.download_button(
        label="📥 Télécharger l'exemple",
        data=csv,
        file_name="example_dataset.csv",
        mime="text/csv"
    )