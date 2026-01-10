import streamlit as st
import requests
import time
from PIL import Image


API_URL = "http://127.0.0.1:8000/extract_hybrid"


st.set_page_config(
    page_title="Extraction OCR Facture",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Extraction OCR")
st.write("Téléchargez une facture pour voir l'extraction intelligente en action.")

uploaded_file = st.file_uploader(
    "Uploader une facture (PNG, JPG, JPEG)", 
    type=["png", "jpg", "jpeg"]
)

if uploaded_file:
    col_left, col_right = st.columns([1, 1])

    # ================= COLONNE GAUCHE (IMAGE) =================
    with col_left:
        image = Image.open(uploaded_file)
        st.subheader("🖼 Aperçu de la facture")
        st.image(image, use_container_width=True)

    # ================= COLONNE DROITE (INTELLIGENCE RÉELLE) =================
    with col_right:
        st.subheader("📑 Informations Extraites")
        
        if st.button("🔍 Extraire les données"):
            with st.spinner("Analyse du document par l'IA en cours..."):
                try:

                    response = requests.post(
                        API_URL,
                        files={"file": uploaded_file.getvalue()}
                    )

                    if response.status_code == 200:

                        data = response.json().get("final_result", {})
                        
                        st.success("Extraction terminée avec succès !")


                        
                        st.text_input("Vendeur", data.get("seller_name", ""))
                        st.text_input("Client", data.get("client_name", ""))
                        
                        st.divider()
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.text_input("N° Facture", data.get("invoice_number", ""))
                        with col2:
                            st.text_input("Date", data.get("invoice_date", ""))

                        st.divider()


                        st.text_input("Total TTC", data.get("total", ""))
                        
                       

                    else:
                        st.error(f"Erreur API : {response.status_code}")
                        
                except Exception as e:
                    st.error(f"Erreur de connexion : {e}")