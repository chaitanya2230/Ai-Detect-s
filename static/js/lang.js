// =============================================================================
// lang.js — Multi-language support (English / Hindi / Telugu)
// =============================================================================

let currentLang = "en";
let translations = {};

// ── Load translation JSON from Flask route ──────────────────────────────────
async function loadLanguage(lang) {
  try {
    const res = await fetch(`/translations/${lang}`);
    if (!res.ok) throw new Error("Translation not found");
    translations = await res.json();
    currentLang = lang;
    localStorage.setItem("lang", lang); // remember choice
    applyTranslations();
  } catch (err) {
    console.warn("Could not load translations for:", lang, err);
  }
}

// ── Apply all translations to the page ──────────────────────────────────────
function applyTranslations() {
  const map = {
    "txt-title"            : "title",
    "txt-subtitle"         : "subtitle",
    "txt-language"         : "language",
    "txt-login"            : "login",
    "txt-signup"           : "signup",
    "txt-signup-btn"       : "signup",
    "txt-logout"           : "logout",
    "txt-upload-label"     : "upload_label",
    "txt-upload-hint"      : "upload_hint",
    "txt-predict-btn"      : "predict_btn",
    "txt-analyzing"        : "analyzing",
    "txt-result-title"     : "result_title",
    "txt-disease-label"    : "disease_label",
    "txt-confidence-label" : "confidence_label",
    "txt-advice-label"     : "advice_label",
    "txt-duration-label"   : "duration_label",
    "txt-precautions-label": "precautions_label",
    "txt-disclaimer"       : "disclaimer",
    "txt-voice-hint"       : "voice_hint",
    "txt-name-label"       : "name_label",
    "txt-email-label"      : "email_label",
    "txt-password-label"   : "password_label",
    "txt-no-account"       : "no_account",
    "txt-has-account"      : "has_account",
    "txt-welcome"          : "welcome",
    "txt-signup-title"     : "signup_title",
    "txt-home"             : "home",
    "txt-login-link"       : "login",
  };

  for (const [elemId, key] of Object.entries(map)) {
    const el = document.getElementById(elemId);
    if (el && translations[key]) {
      el.textContent = translations[key];
    }
  }
}

// ── Helper used by login/signup pages ───────────────────────────────────────
function t(key) {
  return translations[key] || key;
}

// ── Called by the <select> onchange ─────────────────────────────────────────
function changeLanguage(lang) {
  loadLanguage(lang);
}

// ── Initialise on page load ──────────────────────────────────────────────────
(async function init() {
  const saved = localStorage.getItem("lang") || "en";

  // Set dropdown to saved language
  const sel = document.getElementById("lang-select");
  if (sel) sel.value = saved;

  await loadLanguage(saved);
})();
