import pandas as pd
import spacy
from spacy.tokens import DocBin
import json
import os
import glob
import re

root_path = r"C:\Users\HP\.cache\kagglehub\datasets\osamahosamabdellatif\high-quality-invoice-images-for-ocr\versions\3"
nlp = spacy.blank("en")

def clean_text(text):
    return re.sub(r'\s+', ' ', str(text)).strip()

def extract_entities_from_json(data):
    """Transforme un JSON complexe en une liste plate de (label, valeur)"""
    flat_entities = []
    
    # 1. Extraction du bloc 'invoice'
    inv = data.get('invoice', {})
    for k in ['client_name', 'seller_name', 'invoice_number', 'invoice_date']:
        if inv.get(k): flat_entities.append((k.upper(), str(inv[k])))
    
    # 2. Extraction du bloc 'subtotal'
    sub = data.get('subtotal', {})
    if sub.get('total'): flat_entities.append(('TOTAL_AMOUNT', str(sub['total'])))
    
    # 3. Extraction des 'items' (Designations)
    items = data.get('items', [])
    for i, item in enumerate(items):
        desc = item.get('description')
        if desc:
            # On nettoie les sauts de ligne dans la description pour matcher l'OCR
            flat_entities.append(('ITEM_DESC', clean_text(desc)))
            
    return flat_entities

def create_doc_bin(dataframe):
    db = DocBin()
    processed_count = 0
    total_ents = 0
    
    for _, row in dataframe.iterrows():
        text = clean_text(row['OCRed Text'])
        try:
            full_json = json.loads(row['Json Data'].replace("'", '"')) # Correction des quotes
            flat_labels = extract_entities_from_json(full_json)
        except: continue
        
        doc = nlp.make_doc(text)
        entities = []
        
        for label, val_str in flat_labels:
            val_clean = clean_text(val_str)
            if len(val_clean) < 2: continue
            
            # Recherche de la valeur dans le texte
            start = text.lower().find(val_clean.lower())
            if start != -1:
                end = start + len(val_clean)
                span = doc.char_span(start, end, label=label)
                if span: entities.append(span)

        if entities:
            doc.ents = spacy.util.filter_spans(entities)
            db.add(doc)
            processed_count += 1
            total_ents += len(doc.ents)
            
    return db, processed_count, total_ents

# Execution
csv_files = glob.glob(os.path.join(root_path, "**/*.csv"), recursive=True)
df = pd.concat([pd.read_csv(f) for f in csv_files], ignore_index=True)

train_df = df.sample(frac=0.8, random_state=42)
valid_df = df.drop(train_df.index)

train_db, t_docs, t_ents = create_doc_bin(train_df)
valid_db, v_docs, v_ents = create_doc_bin(valid_df)

train_db.to_disk("train.spacy")
valid_db.to_disk("valid.spacy")

print(f"--- SUCCÈS ENFIN ! ---")
print(f"Docs: {t_docs} | Total Entités: {t_ents}")