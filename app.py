import streamlit as st
import requests
from PIL import Image

API_URL = "http://127.0.0.1:8000/extract_hybrid"

st.set_page_config(
    page_title="Invoice OCR Extraction",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Invoice OCR Extraction")
st.write("Upload an invoice image and extract structured information.")

uploaded_file = st.file_uploader(
    "Upload invoice image",
    type=["png", "jpg", "jpeg"]
)

if uploaded_file:
    col_left, col_right = st.columns([1, 1])

    # ================= LEFT COLUMN (IMAGE) =================
    with col_left:
        image = Image.open(uploaded_file)
        st.subheader("🖼 Invoice Preview")
        st.image(image, width=450)

    # ================= RIGHT COLUMN (FORM) =================
    with col_right:
        if st.button("🔍 Extract Information"):
            with st.spinner("Processing invoice..."):
                try:
                    response = requests.post(
                        API_URL,
                        files={"file": uploaded_file.getvalue()}
                    )

                    if response.status_code == 200:
                        data = response.json()["final_result"]

                        st.success("Extraction completed")

                        st.subheader("📑 Extracted Information")

                        st.text_input("Client Name", data.get("client_name", ""))
                        st.text_input("Client Address", data.get("client_address", ""))
                        st.text_input("Seller Name", data.get("seller_name", ""))
                        st.text_input("Seller Address", data.get("seller_address", ""))
                        st.text_input("Invoice Number", data.get("invoice_number", ""))
                        st.text_input("Invoice Date", data.get("invoice_date", ""))
                        st.text_input("Tax", data.get("tax", ""))
                        st.text_input("Discount", data.get("discount", ""))
                        st.text_input("Total Amount", data.get("total", ""))

                    else:
                        st.error("API Error")
                except Exception as e:
                    st.error(f"Connection error: {e}")
