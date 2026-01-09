import kagglehub
import pandas as pd
import os

# 1. Téléchargement (il ne retéléchargera pas tout, il utilisera le cache)
print("Vérification du dataset...")
path = kagglehub.dataset_download("osamahosamabdellatif/high-quality-invoice-images-for-ocr")

print(f"Dataset situé dans : {path}")

# 2. Lister tous les fichiers pour trouver le CSV
files = os.listdir(path)
print(f"Fichiers trouvés : {files}")

csv_files = [f for f in files if f.endswith('.csv')]

if not csv_files:
    # Chercher dans les sous-dossiers si nécessaire
    for root, dirs, filenames in os.walk(path):
        for f in filenames:
            if f.endswith('.csv'):
                csv_files.append(os.path.join(root, f))

if csv_files:
    # On prend le premier CSV trouvé
    csv_path = csv_files[0] if os.path.isabs(csv_files[0]) else os.path.join(path, csv_files[0])
    print(f"Chargement de : {csv_path}")
    df = pd.read_csv(csv_path)
    print("Succès ! Voici les 5 premières lignes :")
    print(df.head())
    
    # Sauvegarder le nom des colonnes pour la suite
    print(f"\nColonnes disponibles : {df.columns.tolist()}")
else:
    print("Erreur : Aucun fichier CSV trouvé dans le dataset.")