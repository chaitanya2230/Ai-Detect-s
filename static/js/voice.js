// =============================================================================
// voice.js — Web Speech API voice input
// =============================================================================

let recognition = null;
let isListening  = false;

// ── Check browser support ────────────────────────────────────────────────────
const SpeechRecognition =
  window.SpeechRecognition || window.webkitSpeechRecognition;

function startVoice() {
  const micBtn    = document.getElementById("mic-btn");
  const voiceInput = document.getElementById("voice-input");

  // ── Not supported ──────────────────────────────────────────────────────────
  if (!SpeechRecognition) {
    voiceInput.placeholder = "Voice not supported in this browser. Try Chrome.";
    micBtn.style.opacity = "0.4";
    return;
  }

  // ── Stop if already listening ──────────────────────────────────────────────
  if (isListening) {
    recognition.stop();
    return;
  }

  // ── Create recognition instance ───────────────────────────────────────────
  recognition = new SpeechRecognition();
  recognition.lang        = getLangCode();  // match UI language
  recognition.interimResults = true;        // show results while speaking
  recognition.maxAlternatives = 1;

  // ── Event Handlers ────────────────────────────────────────────────────────
  recognition.onstart = () => {
    isListening = true;
    micBtn.classList.add("active");
    voiceInput.placeholder = "🎤 Listening... Speak now";
    voiceInput.value = "";
  };

  recognition.onresult = (event) => {
    const transcript = Array.from(event.results)
      .map(r => r[0].transcript)
      .join("");
    voiceInput.value = transcript;
  };

  recognition.onerror = (event) => {
    console.warn("Speech recognition error:", event.error);
    stopListening(micBtn, voiceInput);
    if (event.error === "not-allowed") {
      voiceInput.placeholder = "Microphone access denied. Please allow mic access.";
    } else {
      voiceInput.placeholder = "Error: " + event.error + ". Try again.";
    }
  };

  recognition.onend = () => {
    stopListening(micBtn, voiceInput);
    if (!voiceInput.value) {
      voiceInput.placeholder = "No speech detected. Click 🎤 to try again.";
    }
  };

  recognition.start();
}

function stopListening(micBtn, voiceInput) {
  isListening = false;
  micBtn.classList.remove("active");
  voiceInput.placeholder = "Or type disease name here...";
}

// ── Get BCP-47 language code matching UI language ────────────────────────────
function getLangCode() {
  const lang = localStorage.getItem("lang") || "en";
  const codes = { en: "en-US", hi: "hi-IN", te: "te-IN" };
  return codes[lang] || "en-US";
}
