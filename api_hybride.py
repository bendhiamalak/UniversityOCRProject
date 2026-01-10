import io
import re
import json
import spacy
import ollama
import numpy as np
from PIL import Image
import easyocr
from fastapi import FastAPI, File, UploadFile
import uvicorn

# =========================================================
# 1. INITIALISATION API
# =========================================================

app = FastAPI(title="Système OCR Hybride - Invoice Extraction")

# =========================================================
# 2. FONCTION DE PRÉTRAITEMENT
# =========================================================

def preprocess_image(img: Image.Image) -> Image.Image:
    """
    Redimensionne l'image pour que sa plus grande dimension soit 1600px
    afin d'améliorer la précision de l'OCR.
    """
    max_size = 1600
    w, h = img.size
    scale = min(max_size / w, max_size / h, 1)
    return img.resize((int(w * scale), int(h * scale)))

# =========================================================
# 3. INITIALISATION DES MOTEURS
# =========================================================

# EasyOCR (OCR)
ocr_engine = easyocr.Reader(["en"])  # liste des langues disponibles, ici anglais

# spaCy (NER)
try:
    nlp = spacy.load("./output/model-last")
    print("✅ Modèle spaCy chargé")
except:
    print("❌ Modèle spaCy introuvable")
    nlp = None

# =========================================================
# 4. OCR
# =========================================================

def extract_text_with_easyocr(image_bytes: bytes) -> str:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = preprocess_image(img)

    # EasyOCR retourne une liste de tuples : [(bbox, texte, score), ...]
    results = ocr_engine.readtext(np.array(img))
    lines = [res[1] for res in results]

    text = re.sub(r"\s+", " ", " ".join(lines))
    return text[:4000]

# =========================================================
# 5. REGEX
# =========================================================

def extract_regex(text: str) -> dict:
    res = {}

    num = re.search(r"(Invoice|Facture)\s*(No|#|N°)?\s*[:\-]?\s*([A-Z0-9\-]+)", text, re.I)
    date = re.search(r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}", text)
    total = re.search(r"(Total|Amount Due|TTC)[^\d]{0,10}([\d\s,.]+)", text, re.I)

    if num:
        res["invoice_number"] = num.group(3)
    if date:
        res["invoice_date"] = date.group()
    if total:
        res["total"] = total.group(2).replace(" ", "").replace(",", ".")

    return res

# =========================================================
# 6. NER (spaCy)
# =========================================================

def extract_ner(text: str) -> dict:
    if not nlp:
        return {}

    label_map = {
        "CLIENT_NAME": "client_name",
        "SELLER_NAME": "seller_name",
        "INVOICE_NUMBER": "invoice_number",
        "INVOICE_DATE": "invoice_date",
        "TOTAL_AMOUNT": "total"
    }

    doc = nlp(text)
    return {
        label_map[ent.label_]: ent.text
        for ent in doc.ents
        if ent.label_ in label_map
    }

# =========================================================
# 7. LLM (Qwen via Ollama)
# =========================================================

def extract_llm(text: str) -> dict:
    prompt = f"""
Extract invoice information from the text below.
Return valid JSON only.
If a field is missing, return "".
Do not invent values.

TEXT:
{text}

JSON:
{{
  "client_name": "",
  "client_address": "",
  "seller_name": "",
  "seller_address": "",
  "invoice_number": "",
  "invoice_date": "",
  "tax": "",
  "discount": "",
  "total": ""
}}
"""

    try:
        r = ollama.generate(
            model="qwen2.5:3b",
            prompt=prompt,
            format="json"
        )
        return json.loads(r["response"])
    except Exception as e:
        print("⚠️ LLM error:", e)
        return {}

# =========================================================
# 8. ENDPOINT
# =========================================================

@app.post("/extract_hybrid")
async def extract_hybrid(file: UploadFile = File(...)):
    image = await file.read()
    text = extract_text_with_easyocr(image)

    res_regex = extract_regex(text)
    res_ner = extract_ner(text)
    res_llm = extract_llm(text)

    final = {}

    # PRIORITÉ MÉTIER
    for field in [
        "invoice_number",
        "invoice_date",
        "total",
        "client_name",
        "seller_name",
        "client_address",
        "seller_address",
        "tax",
        "discount"
    ]:
        final[field] = (
            res_regex.get(field)
            or res_ner.get(field)
            or res_llm.get(field, "")
        )

    return {
        "status": "success",
        "text_preview": text[:300],
        "final_result": final
    }

# =========================================================
# 9. RUN
# =========================================================

if __name__ == "__main__":
    uvicorn.run("api_hybride:app", host="127.0.0.1", port=8000, reload=True)
