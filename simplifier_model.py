import os
import certifi

os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

import torch
from transformers import BartTokenizer, BartForConditionalGeneration

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Load pretrained BART summarization model
model_name = "facebook/bart-large-cnn"
tokenizer = BartTokenizer.from_pretrained(model_name)
model = BartForConditionalGeneration.from_pretrained(model_name).to(device)

def simplify_text(text: str) -> str:
    if text is None or str(text).strip() == "":
        return ""

    prompt = f"Simplify this sentence: {text.strip()}"
    inputs = tokenizer([prompt], max_length=1024, truncation=True, return_tensors="pt").to(device)

    try:
        summary_ids = model.generate(
            inputs["input_ids"],
            num_beams=4,
            length_penalty=2.0,
            max_length=80,
            min_length=15,
            no_repeat_ngram_size=3,
            early_stopping=True
        )
        return tokenizer.decode(summary_ids[0], skip_special_tokens=True).strip()
    except Exception as e:
        print("Simplification error:", e)
        return text
