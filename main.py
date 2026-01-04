import os
import certifi

os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

import pandas as pd
from datasets import load_dataset
from preprocess_data import load_and_preprocess
from simplifier_model import simplify_text

os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

os.makedirs("./data/raw", exist_ok=True)
os.makedirs("./data/processed", exist_ok=True)
os.makedirs("./data/simplified", exist_ok=True)

datasets_to_download = {
    "wikismall": "acloudfan/wikismall",
    #"wikilarge": "turku/wikilarge"
}

# Limit rows for testing
ROW_LIMIT = 100

for name, hf_id in datasets_to_download.items():
    raw_file = f"./data/raw/{name}_raw.csv"
    processed_file = f"./data/processed/{name}_processed.csv"
    simplified_file = f"./data/simplified/{name}_simplified.csv"

    if not os.path.exists(raw_file):
        print(f"Downloading {name} dataset...")
        dataset = load_dataset(hf_id, split="train")
        dataset.to_pandas().to_csv(raw_file, index=False)
    else:
        print(f"Loading {name} dataset from local CSV...")
        dataset = pd.read_csv(raw_file)

    print(f"Preprocessing {name} text...")
    df = load_and_preprocess(raw_file, text_column="text", limit=ROW_LIMIT)
    df.to_csv(processed_file, index=False)
    print(f"{name} preprocessed data saved to {processed_file}")

    batch_size = 50
    simplified_texts = []

    print(f"Simplifying {name} text in batches...")
    for start_idx in range(0, len(df), batch_size):
        end_idx = min(start_idx + batch_size, len(df))
        batch = df["processed_text"][start_idx:end_idx]
        print(f"  Processing rows {start_idx}–{end_idx-1}...")

        simplified_batch = [simplify_text(text) for text in batch]
        simplified_texts.extend(simplified_batch)

    df["simplified_text"] = simplified_texts
    df.to_csv(simplified_file, index=False)
    print(f"{name} simplified text saved to {simplified_file}\n")

print("All datasets processed and simplified successfully!")
