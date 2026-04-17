// =============================================================================
// main.js — Main page logic: upload, drag-drop, prediction, result display
// =============================================================================

let selectedFile = null;

// ── Disease Icons ─────────────────────────────────────────────────────────────
const DISEASE_ICONS = {
  "Acne"        : "🔴",
  "Eczema"      : "🟠",
  "Psoriasis"   : "🟡",
  "Nail Fungus" : "🍄",
};

// =============================================================================
// IMAGE UPLOAD & DRAG-DROP
// =============================================================================

function handleFileSelect(event) {
  const file = event.target.files[0];
  if (file) loadPreview(file);
}

function handleDrop(event) {
  event.preventDefault();
  const dropzone = document.getElementById("dropzone");
  dropzone.classList.remove("drag-over");

  const file = event.dataTransfer.files[0];
  if (file && file.type.startsWith("image/")) {
    loadPreview(file);
  } else {
    showError("Please drop an image file (PNG, JPG, JPEG).");
  }
}

function handleDragOver(event) {
  event.preventDefault();
  document.getElementById("dropzone").classList.add("drag-over");
}

function handleDragLeave(event) {
  document.getElementById("dropzone").classList.remove("drag-over");
}

function loadPreview(file) {
  selectedFile = file;

  // Show image preview, hide dropzone
  const reader = new FileReader();
  reader.onload = (e) => {
    const previewImg = document.getElementById("preview-img");
    const previewBox = document.getElementById("preview-box");
    const dropzone   = document.getElementById("dropzone");

    previewImg.src       = e.target.result;
    previewBox.style.display = "flex";
    dropzone.style.display   = "none";
  };
  reader.readAsDataURL(file);

  // Clear any previous results/errors
  hideResult();
  hideError();
}

function removeImage() {
  selectedFile = null;
  document.getElementById("img-input").value        = "";
  document.getElementById("preview-box").style.display = "none";
  document.getElementById("dropzone").style.display    = "block";
  hideResult();
  hideError();
}

// =============================================================================
// PREDICTION
// =============================================================================

async function analyzeImage() {
  const voiceText = document.getElementById("voice-input").value.trim();

  // Must have either an image OR voice text
  if (!selectedFile && !voiceText) {
    showError("Please upload an image or use voice input first.");
    return;
  }

  // Show loader, disable button
  setAnalyzing(true);
  hideResult();
  hideError();

  try {
    let result;

    if (selectedFile) {
      // ── Send image to /predict ─────────────────────────────────────────────
      const formData = new FormData();
      formData.append("image", selectedFile);

      const res = await fetch("/predict", {
        method: "POST",
        body: formData
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.error || "Prediction failed.");
      }

      result = await res.json();

    } else {
      // ── NEW: Fetch Real-Time AI for voice/text input ──────────────────────
      const res = await fetch("/predict_text", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: voiceText })
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.error || "Text analysis failed.");
      }

      result = await res.json();
    }

    displayResult(result);

  } catch (err) {
    showError(err.message || "Something went wrong. Please try again.");
  } finally {
    setAnalyzing(false);
  }
}

// =============================================================================
// DISPLAY RESULT
// =============================================================================

function displayResult(data) {
  const disease     = data.disease    || "Unknown";
  const confidence  = data.confidence || "0%";
  const duration    = data.duration   || "Consult a doctor.";
  const precautions = data.precautions || "Please consult a dermatologist.";

  // Disease name & icon
  document.getElementById("disease-name").textContent  = disease;
  document.getElementById("disease-emoji").textContent = DISEASE_ICONS[disease] || "🔬";

  // Confidence bar — animate fill
  const pct = parseFloat(confidence.replace("%", "")) || 0;
  document.getElementById("confidence-value").textContent = `${pct.toFixed(1)}%`;
  setTimeout(() => {
    document.getElementById("confidence-bar").style.width = `${pct}%`;
  }, 100);

  // Info
  document.getElementById("duration-text").textContent    = duration;
  document.getElementById("precautions-text").textContent = precautions;

  // --- Doctor Advice Details ---
  const adviceText  = data.doctor_advice   || "Doctor advice not available.";
  const adviceColor = data.status_color    || "#8888aa";
  const actionLabel = data.action_required || "UNKNOWN";

  const adviceBox = document.getElementById("doctor-advice-text");
  const statusBadge = document.getElementById("status-badge");

  adviceBox.textContent = adviceText;
  statusBadge.textContent = actionLabel;
  statusBadge.style.backgroundColor = adviceColor;

  // Show result card
  const resultCard = document.getElementById("result-card");
  resultCard.style.display = "block";
  resultCard.scrollIntoView({ behavior: "smooth", block: "start" });
}

// =============================================================================
// HELPERS
// =============================================================================

function setAnalyzing(state) {
  const btn      = document.getElementById("analyze-btn");
  const loaderBox = document.getElementById("loader-box");

  btn.disabled = state;
  loaderBox.style.display = state ? "flex" : "none";

  if (!state) {
    btn.querySelector("#txt-predict-btn").textContent = translations["predict_btn"] || "Analyze Image";
  }
}

function resetForm() {
  removeImage();
  document.getElementById("voice-input").value = "";
  hideResult();
  hideError();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function hideResult() {
  const card = document.getElementById("result-card");
  card.style.display = "none";
  document.getElementById("confidence-bar").style.width = "0%";
}

function showError(msg) {
  const box = document.getElementById("error-box");
  document.getElementById("error-msg").textContent = msg;
  box.style.display = "flex";
  box.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function hideError() {
  document.getElementById("error-box").style.display = "none";
}
