# import pandas as pd
# import pickle
# import os
# import re
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.linear_model import LogisticRegression
# from sklearn.model_selection import train_test_split
# from sklearn.metrics import accuracy_score, classification_report

# # ── Suspicious URL patterns ───────────────────────────
# SUSPICIOUS_PATTERNS = [
#     r'@',                    # @ in URL
#     r'\/\/.*\/\/',           # double slashes
#     r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}',  # IP address
#     r'bit\.ly|tinyurl|goo\.gl|t\.co',        # URL shorteners
#     r'login|verify|account|secure|update|confirm|banking|paypal|ebay',
#     r'\.tk|\.ml|\.ga|\.cf|\.gq',             # free suspicious TLDs
#     r'urgent|free|winner|prize|click|suspend',
# ]

# def extract_url_features(url):
#     url = str(url).lower()
#     features = []
#     features.append(len(url))
#     features.append(url.count('.'))
#     features.append(url.count('-'))
#     features.append(url.count('@'))
#     features.append(url.count('//'))
#     features.append(url.count('/'))
#     features.append(url.count('?'))
#     features.append(url.count('='))
#     features.append(url.count('&'))
#     features.append(1 if re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', url) else 0)
#     features.append(1 if any(s in url for s in ['bit.ly','tinyurl','goo.gl']) else 0)
#     features.append(1 if any(s in url for s in ['login','verify','account','secure','banking']) else 0)
#     features.append(1 if re.search(r'\.tk|\.ml|\.ga|\.cf|\.gq', url) else 0)
#     features.append(len(re.findall(r'\d', url)))
#     features.append(1 if 'https' in url else 0)
#     return features

# def get_suspicious_flags(url):
#     flags = []
#     url_lower = url.lower()
#     if re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', url):
#         flags.append("IP address used instead of domain name")
#     if '@' in url:
#         flags.append("@ symbol detected in URL")
#     if url.count('.') > 4:
#         flags.append("Excessive subdomains detected")
#     if any(s in url_lower for s in ['bit.ly','tinyurl','goo.gl','t.co']):
#         flags.append("URL shortener detected")
#     if any(s in url_lower for s in ['login','verify','account','secure','banking','paypal']):
#         flags.append("Sensitive keyword in URL")
#     if re.search(r'\.tk|\.ml|\.ga|\.cf|\.gq', url_lower):
#         flags.append("Suspicious free TLD detected")
#     if len(url) > 75:
#         flags.append("Unusually long URL")
#     if url.count('-') > 3:
#         flags.append("Multiple hyphens in domain")
#     if not flags:
#         flags.append("No strong phishing indicators found")
#     return flags

# def train_url_model():
#     print("Loading phishing URL dataset...")
#     df = pd.read_csv('dataset/phishing_site_urls.csv')

#     print(f"Columns found: {df.columns.tolist()}")

#     # Handle column names
#     if 'URL' in df.columns and 'Label' in df.columns:
#         df = df.rename(columns={'URL': 'url', 'Label': 'label'})
#     elif 'url' in df.columns and 'status' in df.columns:
#         df = df.rename(columns={'status': 'label'})

#     df = df[['url', 'label']].dropna()

#     # Normalize labels to 0/1
#     unique_labels = df['label'].unique()
#     print(f"Unique labels: {unique_labels}")

#     if df['label'].dtype == object:
#         df['label'] = df['label'].apply(
#             lambda x: 1 if str(x).lower() in ['bad', 'phishing', '1', 'spam'] else 0
#         )

#     print(f"Total URLs: {len(df)}")
#     print(f"Phishing: {df['label'].sum()} | Legit: {len(df) - df['label'].sum()}")

#     # Sample if too large
#     if len(df) > 100000:
#         df = df.sample(100000, random_state=42)
#         print(f"Sampled to 100,000 rows")

#     # TF-IDF on raw URLs
#     print("Training URL model...")
#     X_train, X_test, y_train, y_test = train_test_split(
#         df['url'], df['label'], test_size=0.2, random_state=42
#     )

#     vectorizer = TfidfVectorizer(
#         analyzer='char_wb',
#         ngram_range=(3, 5),
#         max_features=50000,
#         sublinear_tf=True
#     )
#     X_train_vec = vectorizer.fit_transform(X_train)
#     X_test_vec = vectorizer.transform(X_test)

#     model = LogisticRegression(max_iter=1000, class_weight='balanced')
#     model.fit(X_train_vec, y_train)

#     y_pred = model.predict(X_test_vec)
#     accuracy = accuracy_score(y_test, y_pred)
#     print(f"URL Model Accuracy: {accuracy * 100:.2f}%")
#     print(classification_report(y_test, y_pred, target_names=['Legit', 'Phishing']))

#     os.makedirs('backend', exist_ok=True)
#     with open('backend/url_model.pkl', 'wb') as f:
#         pickle.dump(model, f)
#     with open('backend/url_vectorizer.pkl', 'wb') as f:
#         pickle.dump(vectorizer, f)

#     print("URL model saved!")
#     return model, vectorizer

# # Load or train model
# def load_url_model():
#     if os.path.exists('backend/url_model.pkl') and os.path.exists('backend/url_vectorizer.pkl'):
#         with open('backend/url_model.pkl', 'rb') as f:
#             model = pickle.load(f)
#         with open('backend/url_vectorizer.pkl', 'rb') as f:
#             vectorizer = pickle.load(f)
#         return model, vectorizer
#     else:
#         return train_url_model()

# URL_MODEL, URL_VECTORIZER = load_url_model()

# def analyze_url(url):
#     try:
#         url = url.strip()
#         if not url.startswith('http'):
#             url = 'http://' + url

#         # ML prediction
#         url_vec = URL_VECTORIZER.transform([url])
#         prediction = URL_MODEL.predict(url_vec)[0]
#         proba = URL_MODEL.predict_proba(url_vec)[0]

#         is_phishing = bool(prediction == 1)
#         phishing_confidence = float(proba[1])

#         # Heuristic flags
#         flags = get_suspicious_flags(url)

#         # Boost confidence if heuristics also flag it
#         real_flags = [f for f in flags if f != "No strong phishing indicators found"]
#         if real_flags and phishing_confidence < 0.5:
#             phishing_confidence = min(phishing_confidence + (len(real_flags) * 0.1), 0.95)
#             is_phishing = phishing_confidence >= 0.5

#         confidence = round(phishing_confidence * 100, 1)

#         if confidence >= 70:
#             risk_level = "High"
#         elif confidence >= 40:
#             risk_level = "Medium"
#         else:
#             risk_level = "Low"

#         return {
#             "url": url,
#             "is_phishing": is_phishing,
#             "label": "Phishing URL" if is_phishing else "Safe URL",
#             "confidence": confidence,
#             "risk_level": risk_level,
#             "flags": flags
#         }

#     except Exception as e:
#         return {"error": f"URL analysis failed: {str(e)}"}


# if __name__ == '__main__':
#     train_url_model()








import pandas as pd
import pickle
import os
import re
import tldextract
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from scipy.sparse import hstack
from urllib.parse import urlparse

# Major brands to check for impersonation (subdomain spoofing)
TARGETED_BRANDS = ['google', 'microsoft', 'paypal', 'apple', 'amazon', 'netflix', 'facebook']

def normalize_url(url):
    """
    Cleans and standardizes URLs to prevent crashes and ensure 
    identical features for different protocols/prefixes.
    """
    try:
        url = str(url).strip().lower()
        # Remove brackets that cause "Invalid IPv6" ValueErrors
        url = url.replace('[', '').replace(']', '')
        
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        parsed = urlparse(url)
        # Remove 'www.' and get core domain + path
        domain = parsed.netloc.replace('www.', '')
        path = parsed.path.rstrip('/')
        
        normalized = f"{domain}{path}{parsed.query}"
        return normalized if normalized else "invalid_url"
    except:
        return "invalid_url"

def extract_url_features(url):
    """
    Extracts structural metadata. Used for both training and inference.
    """
    # Use re to strip protocol/www for accurate length/dot counts
    clean_url = re.sub(r'^https?:\/\/(www\.)?', '', str(url).lower())
    ext = tldextract.extract(url)
    
    features = []
    features.append(len(clean_url))
    features.append(clean_url.count('.'))
    features.append(clean_url.count('-'))
    features.append(clean_url.count('@'))
    features.append(len(re.findall(r'\d', clean_url))) # Digit density
    
    # Brand Impersonation logic
    brand_impersonation = 0
    for brand in TARGETED_BRANDS:
        if brand in clean_url and brand != ext.domain:
            brand_impersonation = 1
            break
    features.append(brand_impersonation)
    
    # Infrastructure flags
    features.append(1 if ext.suffix in ['tk', 'ml', 'ga', 'cf', 'gq'] else 0)
    features.append(1 if re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', clean_url) else 0)
    
    return features

def train_url_model():
    print("🚀 Starting Hybrid Model Training...")
    dataset_path = 'dataset/phishing_site_urls.csv'
    
    if not os.path.exists(dataset_path):
        print(f"❌ Error: Dataset not found at {dataset_path}")
        return

    df = pd.read_csv(dataset_path)
    # Flexible column naming
    df = df.rename(columns={'URL': 'url', 'Label': 'label', 'status': 'label'}).dropna()
    df['label'] = df['label'].apply(lambda x: 1 if str(x).lower() in ['bad', 'phishing', '1'] else 0)
    
    if len(df) > 100000:
        df = df.sample(100000, random_state=42)

    print("Standardizing training data (Normalization)...")
    df['normalized_url'] = df['url'].astype(str).apply(normalize_url)

    X_train_raw, X_test_raw, y_train, y_test = train_test_split(
        df['normalized_url'], df['label'], test_size=0.2, random_state=42
    )

    print("Vectorizing Textual Patterns (TF-IDF)...")
    vectorizer = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), max_features=15000)
    X_train_tfidf = vectorizer.fit_transform(X_train_raw)
    X_test_tfidf = vectorizer.transform(X_test_raw)

    print("Extracting Structural Features...")
    X_train_struct = np.array([extract_url_features(u) for u in X_train_raw])
    X_test_struct = np.array([extract_url_features(u) for u in X_test_raw])

    scaler = StandardScaler()
    X_train_struct = scaler.fit_transform(X_train_struct)
    X_test_struct = scaler.transform(X_test_struct)

    print("Combining Features into Hybrid Matrix...")
    X_train_final = hstack([X_train_tfidf, X_train_struct])
    X_test_final = hstack([X_test_tfidf, X_test_struct])

    model = LogisticRegression(max_iter=1000, class_weight={0: 1, 1: 0.8})
    model.fit(X_train_final, y_train)

    os.makedirs('backend', exist_ok=True)
    with open('backend/url_model.pkl', 'wb') as f: pickle.dump(model, f)
    with open('backend/url_vectorizer.pkl', 'wb') as f: pickle.dump(vectorizer, f)
    with open('backend/url_scaler.pkl', 'wb') as f: pickle.dump(scaler, f)
    print("✅ Training complete. 3 model files saved in backend/")

def analyze_url(url):
    try:
        # Load artifacts
        with open('backend/url_model.pkl', 'rb') as f: model = pickle.load(f)
        with open('backend/url_vectorizer.pkl', 'rb') as f: vectorizer = pickle.load(f)
        with open('backend/url_scaler.pkl', 'rb') as f: scaler = pickle.load(f)

        norm_url = normalize_url(url)
        
        tfidf_feat = vectorizer.transform([norm_url])
        struct_feat = scaler.transform([extract_url_features(norm_url)])
        combined = hstack([tfidf_feat, struct_feat])
        
        proba = model.predict_proba(combined)[0][1]
        is_phishing = proba >= 0.5
        
        return {
            "url": url,
            "is_phishing": bool(is_phishing),
            "confidence": round(proba * 100, 1),
            "risk_level": "High" if proba > 0.75 else "Medium" if proba > 0.45 else "Low",
            "normalized_as": norm_url
        }
    except Exception as e:
        return {"error": f"Analysis failed: {str(e)}"}

if __name__ == '__main__':
    train_url_model()