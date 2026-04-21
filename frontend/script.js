// // Tab switching
// document.querySelectorAll(".tab").forEach(btn => {
//     btn.addEventListener("click", () => {
//         document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
//         document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active"));

//         btn.classList.add("active");
//         document.getElementById(btn.dataset.tab).classList.add("active");
//     });
// });

// const API = "http://127.0.0.1:5000/api";

// // TEXT
// async function analyzeText() {
//     const message = document.getElementById("textInput").value;
//     const res = await fetch(`${API}/analyze-text`, {
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//         body: JSON.stringify({ message })
//     });
//     document.getElementById("textResult").textContent = JSON.stringify(await res.json(), null, 2);
// }

// // URL
// async function analyzeURL() {
//     const url = document.getElementById("urlInput").value;
//     const res = await fetch(`${API}/analyze-url`, {
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//         body: JSON.stringify({ url })
//     });
//     document.getElementById("urlResult").textContent = JSON.stringify(await res.json(), null, 2);
// }

// // IMAGE
// async function analyzeImage() {
//     const file = document.getElementById("imageInput").files[0];
//     const form = new FormData();
//     form.append("image", file);

//     const res = await fetch(`${API}/analyze-image`, { method: "POST", body: form });
//     document.getElementById("imageResult").textContent = JSON.stringify(await res.json(), null, 2);
// }

// // VIDEO
// async function analyzeVideo() {
//     const file = document.getElementById("videoInput").files[0];
//     const form = new FormData();
//     form.append("video", file);

//     const res = await fetch(`${API}/analyze-video`, { method: "POST", body: form });
//     document.getElementById("videoResult").textContent = JSON.stringify(await res.json(), null, 2);
// }

// // AUDIO
// async function analyzeAudio() {
//     const file = document.getElementById("audioInput").files[0];
//     const form = new FormData();
//     form.append("audio", file);

//     const res = await fetch(`${API}/analyze-audio`, { method: "POST", body: form });
//     document.getElementById("audioResult").textContent = JSON.stringify(await res.json(), null, 2);
// }





// --- Tab Switching Logic ---
document.querySelectorAll(".tab").forEach(btn => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
        document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active"));
        btn.classList.add("active");
        const activeTab = document.getElementById(btn.dataset.tab);
        if (activeTab) activeTab.classList.add("active");
    });
});

const API = "http://127.0.0.1:5000/api";

// --- UI Update Helper Function ---
function updateVisuals(type, data) {
    const container = document.getElementById(`${type}ResultCard`);
    const statusText = document.getElementById(`${type}Status`);
    const gauge = document.getElementById(`${type}Gauge`);
    const confText = document.getElementById(`${type}Confidence`);
    const icon = document.getElementById(`${type}Icon`);
    const jsonPre = document.getElementById(`${type}JSON`);

    // Reveal and reset
    container.classList.remove('hidden', 'risk-high', 'risk-low');
    
    // Check if result is malicious (works for all detectors)
    const isMalicious = data.is_phishing || data.is_deepfake || data.label === "Phishing";
    
    if (isMalicious) {
        container.classList.add('risk-high');
        statusText.innerText = (type === 'text' || type === 'url') ? "Phishing Alert!" : "Deepfake Detected!";
        if (icon) icon.innerText = "🚨";
    } else {
        container.classList.add('risk-low');
        statusText.innerText = "Verified Safe";
        if (icon) icon.innerText = "🛡️";
    }

    // Special handling for Text Keywords (if your API returns them)
    if (type === 'text' && data.suspicious_keywords) {
        const details = document.getElementById('textDetails');
        const keywords = document.getElementById('textKeywords');
        details.classList.remove('hidden');
        keywords.innerText = data.suspicious_keywords.join(", ");
    }

    // Animate Gauge
    const confidence = data.confidence || 0;
    gauge.style.width = confidence + "%";
    confText.innerText = `Phishing/Risk Confidence: ${confidence}%`;
    
    // Technical Data
    jsonPre.textContent = JSON.stringify(data, null, 2);
}

// Helper to toggle JSON view
function toggleDebug(id) {
    document.getElementById(id).classList.toggle('hidden');
}

// --- API Calls ---

// TEXT ANALYSIS
async function analyzeText() {
    const message = document.getElementById("textInput").value;
    if (!message) return alert("Please enter text");
    
    try {
        const res = await fetch(`${API}/analyze-text`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        });
        const data = await res.json();
        updateVisuals('text', data);
    } catch (e) {
        alert("Error connecting to server. Check if app.py is running.");
    }
}

// URL ANALYSIS
async function analyzeURL() {
    const url = document.getElementById("urlInput").value;
    if (!url) return alert("Please enter a URL");

    try {
        const res = await fetch(`${API}/analyze-url`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url })
        });
        const data = await res.json();
        updateVisuals('url', data);
    } catch (e) {
        alert("Error analyzing URL.");
    }
}

// MEDIA ANALYSIS (Image, Video, Audio)
async function analyzeMedia(type) {
    const fileInput = document.getElementById(`${type}Input`);
    const file = fileInput.files[0];
    if (!file) return alert(`Please select an ${type} file`);

    const form = new FormData();
    form.append(type, file);

    try {
        const res = await fetch(`${API}/analyze-${type}`, { method: "POST", body: form });
        const data = await res.json();
        updateVisuals(type, data);
    } catch (e) {
        alert(`Error analyzing ${type}.`);
    }
}

// Media call wrappers
const analyzeImage = () => analyzeMedia('image');
const analyzeVideo = () => analyzeMedia('video');
const analyzeAudio = () => analyzeMedia('audio');