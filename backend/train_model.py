import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import pickle
import os
import re

print("=" * 50)
print("TRAINING COMBINED PHISHING DETECTOR")
print("=" * 50)

# ── 1. Load SMS Spam dataset ──────────────────────────
print("\n[1/3] Loading SMS spam dataset...")
sms_df = pd.read_csv('dataset/spam.csv', encoding='latin-1')
sms_df = sms_df[['v1', 'v2']].rename(columns={'v1': 'label', 'v2': 'message'})
sms_df['label'] = sms_df['label'].map({'ham': 0, 'spam': 1})
sms_df = sms_df.dropna()
print(f"    SMS samples: {len(sms_df)} | Spam: {sms_df['label'].sum()} | Ham: {len(sms_df) - sms_df['label'].sum()}")

# ── 2. Load Enron Email dataset (sample to save memory) ──
print("\n[2/3] Loading Enron email dataset (sampling 20,000 rows)...")
email_df = pd.read_csv('dataset/emails.csv', usecols=['message'], nrows=20000)
email_df = email_df.dropna()

def extract_email_body(raw):
    try:
        parts = str(raw).split('\n\n', 1)
        return parts[1][:500] if len(parts) > 1 else parts[0][:500]
    except:
        return str(raw)[:500]

def is_phishing_email(text):
    text = text.lower()
    phishing_patterns = [
        'click here', 'verify your account', 'suspended', 'urgent',
        'confirm your', 'password', 'winner', 'free offer', 'limited time',
        'act now', 'congratulations', 'bank account', 'credit card',
        'social security', 'wire transfer', 'nigerian', 'lottery'
    ]
    score = sum(1 for p in phishing_patterns if p in text)
    return 1 if score >= 2 else 0

print("    Extracting email bodies...")
email_df['message'] = email_df['message'].apply(extract_email_body)
email_df['label'] = email_df['message'].apply(is_phishing_email)
email_df = email_df[['message', 'label']].dropna()
print(f"    Email samples: {len(email_df)} | Phishing: {email_df['label'].sum()} | Legit: {len(email_df) - email_df['label'].sum()}")

# ── 3. Combine datasets ───────────────────────────────
print("\n[3/3] Combining datasets...")
combined_df = pd.concat([
    sms_df.rename(columns={'message': 'message'}),
    email_df
], ignore_index=True).sample(frac=1, random_state=42).reset_index(drop=True)

print(f"    Total samples: {len(combined_df)}")
print(f"    Phishing/Spam: {combined_df['label'].sum()}")
print(f"    Legit/Ham: {len(combined_df) - combined_df['label'].sum()}")

# ── Train ─────────────────────────────────────────────
print("\nTraining TF-IDF vectorizer...")
X_train, X_test, y_train, y_test = train_test_split(
    combined_df['message'], combined_df['label'],
    test_size=0.2, random_state=42
)

vectorizer = TfidfVectorizer(
    stop_words='english',
    max_features=10000,
    ngram_range=(1, 2),
    sublinear_tf=True
)
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

print("Training Logistic Regression model...")
model = LogisticRegression(max_iter=1000, C=1.0, class_weight='balanced')
model.fit(X_train_vec, y_train)

y_pred = model.predict(X_test_vec)
accuracy = accuracy_score(y_test, y_pred)
print(f"\nModel Accuracy: {accuracy * 100:.2f}%")
print(classification_report(y_test, y_pred, target_names=['Legit', 'Phishing']))

# ── Save ──────────────────────────────────────────────
os.makedirs('backend', exist_ok=True)
with open('backend/model.pkl', 'wb') as f:
    pickle.dump(model, f)
with open('backend/vectorizer.pkl', 'wb') as f:
    pickle.dump(vectorizer, f)

print("\nModel saved to backend/model.pkl")
print("Vectorizer saved to backend/vectorizer.pkl")
print("Training complete!")








