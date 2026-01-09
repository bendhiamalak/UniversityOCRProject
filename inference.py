import spacy
import json

# On essaie de charger le modèle "last" puisqu'il a fini le cycle
try:
    nlp = spacy.load("./output/model-last")
    print("Modèle chargé.")
except:
    print("Modèle non trouvé dans ./output/model-last")
    exit()

# Test avec un texte du dataset pour être sûr
test_text = "Invoice no: 84652373 Date of issue: 02/23/2021 Supplier: Clark-Foster Total: 150.00"
doc = nlp(test_text)

results = {ent.label_: ent.text for ent in doc.ents}
print("\nRésultat JSON :", json.dumps(results, indent=4))