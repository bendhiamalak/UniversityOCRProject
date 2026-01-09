import streamlit as st
import requests, json
from PIL import Image

st.set_page_config(page_title="Invoice Parser 2026", layout="wide")

st.title("📄 Invoice Intelligent Parser")
api_url = "http://127.0.0.1:8000/extract_hybrid"

uploaded_file = st.file_uploader("Charger une facture (PNG, JPG)", type=["png", "jpg", "jpeg"])

if uploaded_file:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Aperçu du Document")
        img = Image.open(uploaded_file)
        # Correction pour Streamlit 2026
        st.image(img, width='stretch')

    with col2:
        st.subheader("Analyse et Extraction")
        if st.button("Lancer l'extraction"):
            with st.spinner("Analyse hybride en cours..."):
                try:
                    # Réinitialiser le pointeur du fichier
                    uploaded_file.seek(0)
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    
                    # Timeout de 120 secondes pour les grandes images (PaddleOCR + Ollama peuvent être lents)
                    r = requests.post(api_url, files=files, timeout=120)
                    
                    if r.status_code == 200:
                        data = r.json()
                        if data.get("status") == "success" and "final_result" in data:
                            st.success("✅ Extraction réussie !")
                            
                            # Affichage des résultats dans un format plus lisible
                            st.subheader("📋 Résultats extraits")
                            result = data["final_result"]
                            
                            # Créer un tableau pour une meilleure présentation
                            for key, value in result.items():
                                if value:  # Afficher seulement les champs non vides
                                    st.write(f"**{key.replace('_', ' ').title()}:** {value}")
                            
                            # JSON complet en expander
                            with st.expander("📄 JSON complet"):
                                st.json(result)
                            
                            # Détails de debug
                            if "debug_info" in data:
                                with st.expander("🔍 Détails des moteurs (Debug)"):
                                    st.write("**Texte OCR (aperçu):**")
                                    st.text(data["debug_info"].get("ocr_text_preview", ""))
                                    st.write("**Sorties des moteurs:**")
                                    st.json(data["debug_info"].get("engines_output", {}))
                        elif data.get("status") == "error":
                            st.error(f"❌ Erreur: {data.get('message', 'Erreur inconnue')}")
                        else:
                            st.error(f"⚠️ Structure de réponse incorrecte")
                            st.json(data)
                    else:
                        try:
                            error_data = r.json()
                            st.error(f"❌ Erreur Serveur ({r.status_code}): {error_data.get('message', 'Erreur inconnue')}")
                        except:
                            st.error(f"❌ Erreur Serveur ({r.status_code}): {r.text}")
                except requests.exceptions.ConnectionError:
                    st.error("❌ Impossible de se connecter au serveur. Vérifiez que le back-end est démarré sur http://127.0.0.1:8000")
                    st.info("💡 Pour démarrer le serveur, exécutez: `python api_hybride.py`")
                except requests.exceptions.Timeout:
                    st.error("⏱️ Timeout: Le traitement prend trop de temps. Essayez avec une image plus petite.")
                except Exception as e:
                    st.error(f"❌ Erreur: {str(e)}")
                    st.exception(e)