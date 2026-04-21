# from flask import Flask, request, jsonify
# from flask_cors import CORS
# import pickle
# import sys
# import os

# sys.path.insert(0, os.path.dirname(__file__))
# from deepfake_detector import analyze_image, analyze_video, analyze_audio
# from url_detector import analyze_url

# app = Flask(__name__)
# CORS(app)

# # ── Load text model ───────────────────────────────────
# with open('backend/model.pkl', 'rb') as f:
#     model = pickle.load(f)
# with open('backend/vectorizer.pkl', 'rb') as f:
#     vectorizer = pickle.load(f)

# SUSPICIOUS_KEYWORDS = [
#     'urgent', 'click', 'verify', 'suspend', 'account', 'password',
#     'free', 'prize', 'winner', 'congratulations', 'limited', 'expires',
#     'immediately', 'warning', 'alert', 'confirm', 'login', 'claim',
#     'reward', 'bank', 'paypal', 'credit', 'legal', 'action', 'now'
# ]

# def highlight_keywords(text):
#     found = []
#     text_lower = text.lower()
#     for word in SUSPICIOUS_KEYWORDS:
#         if word in text_lower:
#             found.append(word)
#     return found

# def get_risk_level(confidence):
#     if confidence >= 0.75:
#         return "High"
#     elif confidence >= 0.45:
#         return "Medium"
#     else:
#         return "Low"

# # ── Routes ────────────────────────────────────────────
# @app.route('/')
# def home():
#     return jsonify({"message": "AI Security Detector API is running!", "version": "2.0"})

# @app.route('/api/health', methods=['GET'])
# def health():
#     return jsonify({"status": "ok", "models": ["text", "url", "image", "video", "audio"]})

# @app.route('/api/analyze-text', methods=['POST'])
# def analyze_text():
#     data = request.get_json()
#     if not data or 'message' not in data:
#         return jsonify({"error": "No message provided"}), 400
#     message = data['message'].strip()
#     if not message:
#         return jsonify({"error": "Message is empty"}), 400

#     message_vec = vectorizer.transform([message])
#     prediction = model.predict(message_vec)[0]
#     proba = model.predict_proba(message_vec)[0]

#     is_spam = bool(prediction == 1)
#     spam_confidence = float(proba[1])
#     suspicious_words = highlight_keywords(message)
#     risk_level = get_risk_level(spam_confidence)

#     return jsonify({
#         "is_phishing": is_spam,
#         "label": "Phishing / Social Engineering" if is_spam else "Safe",
#         "confidence": round(spam_confidence * 100, 1),
#         "risk_level": risk_level,
#         "suspicious_keywords": suspicious_words,
#         "message_analyzed": message
#     })

# @app.route('/api/analyze-url', methods=['POST'])
# def analyze_url_route():
#     data = request.get_json()
#     if not data or 'url' not in data:
#         return jsonify({"error": "No URL provided"}), 400
#     url = data['url'].strip()
#     if not url:
#         return jsonify({"error": "URL is empty"}), 400
#     result = analyze_url(url)
#     return jsonify(result)

# @app.route('/api/analyze-image', methods=['POST'])
# def analyze_image_route():
#     if 'image' not in request.files:
#         return jsonify({"error": "No image uploaded"}), 400
#     file = request.files['image']
#     if file.filename == '':
#         return jsonify({"error": "No file selected"}), 400
#     allowed = {'png', 'jpg', 'jpeg', 'webp'}
#     ext = file.filename.rsplit('.', 1)[-1].lower()
#     if ext not in allowed:
#         return jsonify({"error": "Only PNG, JPG, JPEG, WEBP allowed"}), 400
#     result = analyze_image(file.read())
#     return jsonify(result)

# @app.route('/api/analyze-video', methods=['POST'])
# def analyze_video_route():
#     if 'video' not in request.files:
#         return jsonify({"error": "No video uploaded"}), 400
#     file = request.files['video']
#     if file.filename == '':
#         return jsonify({"error": "No file selected"}), 400
#     allowed = {'mp4', 'avi', 'mov', 'mkv'}
#     ext = file.filename.rsplit('.', 1)[-1].lower()
#     if ext not in allowed:
#         return jsonify({"error": "Only MP4, AVI, MOV, MKV allowed"}), 400
#     result = analyze_video(file.read())
#     return jsonify(result)

# @app.route('/api/analyze-audio', methods=['POST'])
# def analyze_audio_route():
#     if 'audio' not in request.files:
#         return jsonify({"error": "No audio uploaded"}), 400
#     file = request.files['audio']
#     if file.filename == '':
#         return jsonify({"error": "No file selected"}), 400
#     allowed = {'wav', 'mp3', 'ogg', 'flac'}
#     ext = file.filename.rsplit('.', 1)[-1].lower()
#     if ext not in allowed:
#         return jsonify({"error": "Only WAV, MP3, OGG, FLAC allowed"}), 400
#     result = analyze_audio(file.read())
#     return jsonify(result)

# if __name__ == '__main__':
#     print("Starting AI Security Detector API v2.0...")
#     print("Endpoints:")
#     print("  POST /api/analyze-text")
#     print("  POST /api/analyze-url")
#     print("  POST /api/analyze-image")
#     print("  POST /api/analyze-video")
#     print("  POST /api/analyze-audio")
#     print("\nVisit: http://127.0.0.1:5000")
#     app.run(debug=True, port=5000)








from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import sys
import os

# Ensure system path includes the current directory for imports
sys.path.insert(0, os.path.dirname(__file__))

# Import your improved logic modules
from deepfake_detector import analyze_image, analyze_video, analyze_audio
from url_detector import analyze_url

app = Flask(__name__)
CORS(app)

# ── Load Text / Social Engineering Model ──────────────────────────
# This handles the text messages/emails you might want to check
try:
    with open('backend/model.pkl', 'rb') as f:
        text_model = pickle.load(f)
    with open('backend/vectorizer.pkl', 'rb') as f:
        text_vectorizer = pickle.load(f)
    print("✅ Text Model Loaded Successfully")
except Exception as e:
    print(f"⚠️ Warning: Text model not found in backend/ folder: {e}")

# ── Helper for Text Risk Analysis ──────────────────────────────────
def get_risk_level(confidence):
    if confidence >= 75:
        return "High"
    elif confidence >= 45:
        return "Medium"
    else:
        return "Low"

# ── Routes ─────────────────────────────────────────────────────────

@app.route('/')
def home():
    return jsonify({
        "message": "AI Security Detector API is running!", 
        "version": "3.1",
        "status": "Production Ready"
    })

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "models": ["text", "url", "image", "video", "audio"]})

# 1. URL Analysis Route (Uses the Hybrid Model)
@app.route('/api/analyze-url', methods=['POST'])
def analyze_url_route():
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({"error": "No URL provided"}), 400
    
    url = data['url'].strip()
    if not url:
        return jsonify({"error": "URL is empty"}), 400

    # This calls the hybrid logic in url_detector.py
    result = analyze_url(url)
    return jsonify(result)

# 2. Text/Phishing Analysis Route
@app.route('/api/analyze-text', methods=['POST'])
def analyze_text():
    data = request.get_json()
    message = data.get('message', '').strip()
    if not message: 
        return jsonify({"error": "Empty message"}), 400

    # ML Prediction
    vec = text_vectorizer.transform([message])
    proba = text_model.predict_proba(vec)[0][1]
    
    # --- THE FIX: Explicitly cast to standard Python types ---
    is_phishing = bool(proba >= 0.5) 
    confidence = float(round(proba * 100, 1))
    
    return jsonify({
        "is_phishing": is_phishing,
        "confidence": confidence,
        "risk_level": "High" if confidence > 75 else "Medium" if confidence > 45 else "Low"
    })

# 3. Image Deepfake Analysis
@app.route('/api/analyze-image', methods=['POST'])
def analyze_image_route():
    if 'image' not in request.files:
        return jsonify({"error": "No image uploaded"}), 400
    file = request.files['image']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
        
    result = analyze_image(file.read())
    return jsonify(result)

# 4. Video Deepfake Analysis
@app.route('/api/analyze-video', methods=['POST'])
def analyze_video_route():
    if 'video' not in request.files:
        return jsonify({"error": "No video uploaded"}), 400
    file = request.files['video']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
        
    result = analyze_video(file.read())
    return jsonify(result)

# 5. Audio Deepfake Analysis
@app.route('/api/analyze-audio', methods=['POST'])
def analyze_audio_route():
    if 'audio' not in request.files:
        return jsonify({"error": "No audio uploaded"}), 400
    file = request.files['audio']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
        
    result = analyze_audio(file.read())
    return jsonify(result)

# ── Main Entry Point ───────────────────────────────────────────────

if __name__ == '__main__':
    # host='0.0.0.0' allows access from other devices on the same network
    print("Starting AI Security Detector API v3.1...")
    app.run(debug=True, port=5000)