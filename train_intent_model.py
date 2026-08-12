import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
import pickle
import os

def train():
    dataset_path = r"C:\Users\ahmad laptop\Downloads\archive\Bitext_Sample_Customer_Service_Training_Dataset\Training\Bitext_Sample_Customer_Service_Training_Dataset.xlsx"

    print("Loading dataset...")
    df = pd.read_excel(dataset_path)

    print("Columns found:", df.columns.tolist())

    text_col = None
    intent_col = None

    for col in df.columns:
        if 'utterance' in col.lower() or 'text' in col.lower() or 'sentence' in col.lower() or 'query' in col.lower():
            text_col = col
        if 'intent' in col.lower() or 'label' in col.lower() or 'category' in col.lower():
            intent_col = col

    # Fallback if names are completely strange
    if not text_col:
        text_col = df.columns[0]
    if not intent_col:
        intent_col = df.columns[1]

    print(f"Using text column: '{text_col}'")
    print(f"Using intent column: '{intent_col}'")

    df = df.dropna(subset=[text_col, intent_col])
    texts = df[text_col].astype(str)
    labels = df[intent_col].astype(str)

    print(f"Training classifier on {len(texts)} examples. This will take a few seconds...")
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=15000)
    X = vectorizer.fit_transform(texts)
    
    clf = LinearSVC(dual=False)
    clf.fit(X, labels)

    with open("intent_model.pkl", "wb") as f:
        pickle.dump(clf, f)
    with open("intent_vectorizer.pkl", "wb") as f:
        pickle.dump(vectorizer, f)

    print("Training complete! Model and Vectorizer saved successfully.")


