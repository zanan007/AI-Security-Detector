// Tab switching
document.querySelectorAll(".tab").forEach(btn => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
        document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active"));

        btn.classList.add("active");
        document.getElementById(btn.dataset.tab).classList.add("active");
    });
});

const API = "http://127.0.0.1:5000/api";

// TEXT
async function analyzeText() {
    const message = document.getElementById("textInput").value;
    const res = await fetch(`${API}/analyze-text`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message })
    });
    document.getElementById("textResult").textContent = JSON.stringify(await res.json(), null, 2);
}

// URL
async function analyzeURL() {
    const url = document.getElementById("urlInput").value;
    const res = await fetch(`${API}/analyze-url`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url })
    });
    document.getElementById("urlResult").textContent = JSON.stringify(await res.json(), null, 2);
}

// IMAGE
async function analyzeImage() {
    const file = document.getElementById("imageInput").files[0];
    const form = new FormData();
    form.append("image", file);

    const res = await fetch(`${API}/analyze-image`, { method: "POST", body: form });
    document.getElementById("imageResult").textContent = JSON.stringify(await res.json(), null, 2);
}

// VIDEO
async function analyzeVideo() {
    const file = document.getElementById("videoInput").files[0];
    const form = new FormData();
    form.append("video", file);

    const res = await fetch(`${API}/analyze-video`, { method: "POST", body: form });
    document.getElementById("videoResult").textContent = JSON.stringify(await res.json(), null, 2);
}

// AUDIO
async function analyzeAudio() {
    const file = document.getElementById("audioInput").files[0];
    const form = new FormData();
    form.append("audio", file);

    const res = await fetch(`${API}/analyze-audio`, { method: "POST", body: form });
    document.getElementById("audioResult").textContent = JSON.stringify(await res.json(), null, 2);
}