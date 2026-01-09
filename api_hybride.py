import io
import re
import json
import spacy
import ollama
import numpy as np
from PIL import Image
from paddleocr import PaddleOCR
from fastapi import FastAPI, File, UploadFile
from collections import Counter
import uvicorn

# =========================================================
# 1. INITIALISATION API
# =========================================================

app = FastAPI(title="Système OCR Hybride - Decision Voting")

# =========================================================
# 2. INITIALISATION DES MOTEURS
# =========================================================

# ---------- PaddleOCR (VERSION COMPATIBLE) ----------
try:
    ocr_engine = PaddleOCR(
        use_textline_orientation=True,
        lang='en'
    )
except Exception as e:
    print("❌ Erreur initialisation PaddleOCR :", e)
    raise

# ---------- spaCy NER ----------
try:
    nlp = spacy.load("./output/model-last")
except Exception:
    print("⚠️ Modèle spaCy non trouvé dans ./output/model-last")
    nlp = None

# =========================================================
# 3. FONCTIONS D'EXTRACTION
# =========================================================

def extract_text_with_paddle(image_bytes: bytes) -> str:
    """OCR → texte brut"""
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img_array = np.array(img)

    result = ocr_engine.ocr(img_array)

    lines = []
    if result and result[0]:
        for line in result[0]:
            lines.append(line[1][0])

    return " ".join(lines)


def extract_regex(text: str) -> dict:
    """Moteur Regex"""
    results = {}

    date_match = re.search(r'(\d{2}[/-]\d{2}[/-]\d{4})', text)
    inv_num_match = re.search(
        r'(?:Invoice\s*(?:No\.|#)|No)[:\s]*([A-Z0-9-]+)',
        text,
        re.IGNORECASE
    )
    total_match = re.search(
        r'(?:Total|Amount Due|Balance)[:\s]*([\d\s,.]+\d{2})',
        text,
        re.IGNORECASE
    )

    if date_match:
        results["invoice_date"] = date_match.group(1)

    if inv_num_match:
        results["invoice_number"] = inv_num_match.group(1)

    if total_match:
        results["total"] = total_match.group(1).replace(" ", "")

    return results


def extract_ner(text: str) -> dict:
    """Moteur spaCy NER"""
    if nlp is None:
        return {}

    doc = nlp(text)

    mapping = {
        "INVOICE_NUMBER": "invoice_number",
        "INVOICE_DATE": "invoice_date",
        "SELLER_NAME": "seller_name",
        "CLIENT_NAME": "client_name",
        "TOTAL_AMOUNT": "total"
    }

    ner_results = {}
    for ent in doc.ents:
        if ent.label_ in mapping:
            ner_results[mapping[ent.label_]] = ent.text

    return ner_results


def extract_llm(image_bytes: bytes) -> dict:
    """Moteur LLM (Ollama - Moondream)"""

    prompt = """
You are an intelligent invoice parser.
Extract structured data from the invoice image and return ONLY valid JSON.

Fields:
- client_name
- client_address
- seller_name
- seller_address
- invoice_number
- invoice_date (MM/DD/YYYY)
- tax
- discount
- total

If a field is missing, return "".
Do not add explanations.
"""

    try:
        response = ollama.generate(
            model="moondream",
            prompt=prompt,
            images=[image_bytes],
            format="json"
        )
        return json.loads(response["response"])
    except Exception as e:
        print("⚠️ Erreur LLM :", e)
        return {}

# =========================================================
# 4. ENDPOINT API
# =========================================================

@app.post("/extract_hybrid")
async def extract_hybrid(file: UploadFile = File(...)):

    image_data = await file.read()

    # --- OCR ---
    clean_text = extract_text_with_paddle(image_data)

    # --- Engines ---
    res_regex = extract_regex(clean_text)
    res_ner = extract_ner(clean_text)
    res_llm = extract_llm(image_data)

    fields = [
        "client_name",
        "client_address",
        "seller_name",
        "seller_address",
        "invoice_number",
        "invoice_date",
        "tax",
        "discount",
        "total"
    ]

    final_result = {}

    for field in fields:
        candidates = []

        if field in res_regex and res_regex[field]:
            candidates.append(res_regex[field])

        if field in res_ner and res_ner[field]:
            candidates.append(res_ner[field])

        if field in res_llm and res_llm[field]:
            candidates.append(str(res_llm[field]))

        if not candidates:
            final_result[field] = ""
            continue

        # Priorités intelligentes
        if field in ["invoice_number", "invoice_date"] and field in res_regex:
            final_result[field] = res_regex[field]
        elif "address" in field and field in res_llm:
            final_result[field] = res_llm[field]
        else:
            final_result[field] = Counter(candidates).most_common(1)[0][0]

    return {
        "status": "success",
        "final_result": final_result,
        "debug": {
            "ocr_preview": clean_text[:500],
            "regex": res_regex,
            "ner": res_ner,
            "llm": res_llm
        }
    }

# =========================================================
# 5. LANCEMENT
# =========================================================

if __name__ == "__main__":
    uvicorn.run("api_hybride:app", host="127.0.0.1", port=8000, reload=True)
