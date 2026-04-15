import torch
import torchvision.transforms as transforms
from torchvision import models
from PIL import Image
import io
import cv2
import numpy as np
import tempfile
import os

# ── Load ResNet model ─────────────────────────────────
def load_model():
    model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
    model.eval()
    return model

MODEL = load_model()

TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# ── Image Analysis ────────────────────────────────────
def analyze_single_frame(img):
    tensor = TRANSFORM(img).unsqueeze(0)
    with torch.no_grad():
        features = MODEL(tensor)
    arr = features.numpy().flatten()
    return float(arr.std()), float(abs(arr.mean())), float(abs(arr.max()))

def score_from_features(std, mean, max_val):
    score = 0.0
    if std > 2.5:
        score += 0.3
    elif std > 1.8:
        score += 0.15
    if max_val > 8.0:
        score += 0.25
    elif max_val > 5.0:
        score += 0.1
    if mean > 1.5:
        score += 0.2
    return min(max(score, 0.05), 0.95)

def get_indicators(std, mean, max_val):
    indicators = []
    if std > 2.0:
        indicators.append("High feature variance detected")
    if max_val > 6.0:
        indicators.append("Unusual neural activations found")
    if mean > 1.5:
        indicators.append("Abnormal feature distribution")
    if not indicators:
        indicators.append("No strong manipulation indicators found")
    return indicators

def analyze_image(image_bytes):
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        width, height = img.size
        std, mean, max_val = analyze_single_frame(img)

        score = score_from_features(std, mean, max_val)
        aspect_ratio = width / height
        if aspect_ratio < 0.8 or aspect_ratio > 1.5:
            score = min(score + 0.1, 0.95)

        is_deepfake = score >= 0.5
        confidence = round(score * 100, 1)
        risk_level = "High" if confidence >= 70 else "Medium" if confidence >= 40 else "Low"

        return {
            "type": "image",
            "is_deepfake": is_deepfake,
            "label": "Possibly Deepfake" if is_deepfake else "Likely Real",
            "confidence": confidence,
            "risk_level": risk_level,
            "indicators": get_indicators(std, mean, max_val),
            "image_size": f"{width}x{height}"
        }
    except Exception as e:
        return {"error": f"Image analysis failed: {str(e)}"}

# ── Video Analysis ────────────────────────────────────
def analyze_video(video_bytes):
    try:
        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp:
            tmp.write(video_bytes)
            tmp_path = tmp.name

        cap = cv2.VideoCapture(tmp_path)
        if not cap.isOpened():
            os.unlink(tmp_path)
            return {"error": "Could not open video file"}

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        duration = round(total_frames / fps, 1) if fps > 0 else 0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        # Sample up to 10 frames evenly
        sample_count = min(10, total_frames)
        frame_indices = [int(i * total_frames / sample_count) for i in range(sample_count)]

        scores = []
        stds, means, maxs = [], [], []

        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if not ret:
                continue
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            std, mean, max_val = analyze_single_frame(img)
            score = score_from_features(std, mean, max_val)
            scores.append(score)
            stds.append(std)
            means.append(mean)
            maxs.append(max_val)

        cap.release()
        os.unlink(tmp_path)

        if not scores:
            return {"error": "No frames could be extracted"}

        avg_score = float(np.mean(scores))
        score_variance = float(np.std(scores))

        # High variance between frames = more suspicious
        if score_variance > 0.15:
            avg_score = min(avg_score + 0.1, 0.95)

        is_deepfake = avg_score >= 0.5
        confidence = round(avg_score * 100, 1)
        risk_level = "High" if confidence >= 70 else "Medium" if confidence >= 40 else "Low"

        indicators = get_indicators(
            float(np.mean(stds)),
            float(np.mean(means)),
            float(np.mean(maxs))
        )
        if score_variance > 0.15:
            indicators.append("Inconsistent patterns detected across frames")
        if total_frames > 0 and len(scores) < sample_count:
            indicators.append("Some frames could not be processed")

        return {
            "type": "video",
            "is_deepfake": is_deepfake,
            "label": "Possibly Deepfake" if is_deepfake else "Likely Real",
            "confidence": confidence,
            "risk_level": risk_level,
            "indicators": indicators,
            "frames_analyzed": len(scores),
            "total_frames": total_frames,
            "duration_seconds": duration,
            "resolution": f"{width}x{height}"
        }

    except Exception as e:
        return {"error": f"Video analysis failed: {str(e)}"}

# ── Audio Analysis ────────────────────────────────────
def analyze_audio(audio_bytes):
    try:
        import librosa
        import soundfile as sf

        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        # Load audio
        y, sr = librosa.load(tmp_path, sr=None, duration=30)
        os.unlink(tmp_path)

        duration = round(len(y) / sr, 1)

        # Extract audio features
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        spectral_centroid = librosa.feature.spectral_centroid(y=y, sr=sr)
        zero_crossing = librosa.feature.zero_crossing_rate(y)
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)

        mfcc_std = float(np.std(mfcc))
        centroid_mean = float(np.mean(spectral_centroid))
        zcr_mean = float(np.mean(zero_crossing))
        rolloff_mean = float(np.mean(spectral_rolloff))
        chroma_std = float(np.std(chroma))

        # Score based on audio anomalies
        score = 0.0

        # AI-generated audio tends to have very uniform MFCC
        if mfcc_std < 15:
            score += 0.25

        # Unusual spectral centroid
        if centroid_mean > 4000 or centroid_mean < 500:
            score += 0.2

        # Low zero crossing = synthetic/monotone audio
        if zcr_mean < 0.03:
            score += 0.2

        # Unusual chroma variation
        if chroma_std < 0.1:
            score += 0.15

        # Spectral rolloff anomaly
        if rolloff_mean > 8000:
            score += 0.1

        score = min(max(score, 0.05), 0.95)
        is_deepfake = score >= 0.5
        confidence = round(score * 100, 1)
        risk_level = "High" if confidence >= 70 else "Medium" if confidence >= 40 else "Low"

        indicators = []
        if mfcc_std < 15:
            indicators.append("Unusually uniform vocal patterns detected")
        if centroid_mean > 4000 or centroid_mean < 500:
            indicators.append("Abnormal spectral centroid frequency")
        if zcr_mean < 0.03:
            indicators.append("Low zero-crossing rate — possible synthetic voice")
        if chroma_std < 0.1:
            indicators.append("Minimal harmonic variation detected")
        if not indicators:
            indicators.append("No strong audio manipulation indicators found")

        return {
            "type": "audio",
            "is_deepfake": is_deepfake,
            "label": "Possibly AI-Generated" if is_deepfake else "Likely Real Audio",
            "confidence": confidence,
            "risk_level": risk_level,
            "indicators": indicators,
            "duration_seconds": duration,
            "sample_rate": sr,
            "features": {
                "mfcc_std": round(mfcc_std, 3),
                "spectral_centroid": round(centroid_mean, 1),
                "zero_crossing_rate": round(zcr_mean, 4)
            }
        }

    except ImportError:
        return {"error": "librosa not installed. Run: pip install librosa soundfile"}
    except Exception as e:
        return {"error": f"Audio analysis failed: {str(e)}"}