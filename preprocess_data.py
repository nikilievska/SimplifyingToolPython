import os
import re
import pandas as pd
import nltk
from nltk.tokenize import sent_tokenize

# Ensure the sentence tokenizer is available
try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt", quiet=True)

def preprocess_text(text: str) -> str:
    """
    Light, human-friendly preprocessing for text simplification:
    - Handles NaNs/empties safely
    - Splits into sentences and rejoins (keeps punctuation and casing)
    - Collapses weird whitespace
    """
    if text is None:
        return ""
    s = str(text).strip()
    if not s:
        return ""

    # Sentence-split to normalize spacing between sentences
    sentences = [t.strip() for t in sent_tokenize(s) if t.strip()]
    joined = " ".join(sentences)

    # Clean up spacing around punctuation
    joined = re.sub(r"\s+", " ", joined).strip()
    joined = re.sub(r"\s+([,.;:!?])", r"\1", joined)  # no space before punctuation
    joined = re.sub(r"\(\s+", "(", joined)            # no space after '('
    joined = re.sub(r"\s+\)", ")", joined)            # no space before ')'
    return joined

def load_and_preprocess(file_path: str, text_column: str = "text", limit: int | None = None) -> pd.DataFrame:
    """
    Load CSV, apply preprocessing, return DataFrame with 'processed_text'
    """
    df = pd.read_csv(file_path)
    if limit is not None:
        df = df.head(limit)

    if text_column not in df.columns:
        raise ValueError(
            f"Column '{text_column}' not found in {file_path}. "
            f"Available columns: {list(df.columns)}"
        )

    df["processed_text"] = df[text_column].apply(preprocess_text)
    return df

def preprocess_data(input_file: str, output_file: str, text_column: str = "text", limit: int | None = None) -> None:
    """
    Wrapper for preprocessing + saving
    """
    out_dir = os.path.dirname(output_file) or "."
    os.makedirs(out_dir, exist_ok=True)

    df = load_and_preprocess(input_file, text_column=text_column, limit=limit)
    df.to_csv(output_file, index=False)
    print(f"Preprocessed data saved to {output_file}")

# Run directly for testing
if __name__ == "__main__":
    preprocess_data(
        input_file="./data/raw/wikismall_raw.csv",
        output_file="./data/processed/wikismall_processed.csv",
        text_column="text",
        limit=200,  # rows for processing
    )
