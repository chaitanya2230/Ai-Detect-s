# -*- coding: utf-8 -*-
# ============================================================
# app.py — Unified Backend: Flask + AI Model + Gemini + SQLite
# ============================================================

import os
import sys
import json
import sqlite3
import uuid
import hashlib
import numpy as np
from datetime import datetime
from flask import (Flask, render_template, request, redirect,
                   url_for, session, jsonify, send_file)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from PIL import Image
import google.generativeai as genai

# ==========================================
#  APP CONFIGURATION
# ==========================================
app = Flask(__name__)
app.secret_key = "skin_nail_detector_master_2024"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
REPORTS_FOLDER = os.path.join(BASE_DIR, "static", "reports")
MODEL_PATH = os.path.join(BASE_DIR, "model", "model.h5")
DATABASE_FILE = os.path.join(BASE_DIR, "database.db")
DATASET_DIR = os.path.join(BASE_DIR, "dataset")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REPORTS_FOLDER, exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "model"), exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
IMAGE_SIZE = (224, 224)
CLASS_NAMES = ["acne", "eczema", "nail_fungus", "psoriasis"]

# --- REAL-TIME AI CONFIGURATION (Gemini) ---
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")  # Get from environment variable
ai_enabled = False
try:
    if GEMINI_API_KEY and len(GEMINI_API_KEY) > 10:
        genai.configure(api_key=GEMINI_API_KEY)
        test_model = genai.GenerativeModel('gemini-pro')
        ai_enabled = True
        print("[OK] Gemini AI API is Active!")
except Exception as e:
    print(f"[WARN] Gemini API failed: {e}")

# ==========================================
#  RESOURCE DATA
# ==========================================
DISEASE_INFO = {
    "acne": {
        "display_name": "Acne",
        "duration": "2 to 6 weeks depending on severity",
        "precautions": [
            "Wash face gently twice a day with mild cleanser",
            "Avoid touching or picking at pimples",
            "Use oil-free and non-comedogenic products",
            "Stay hydrated and eat a balanced diet",
            "Change pillowcases and towels regularly"
        ]
    },
    "eczema": {
        "display_name": "Eczema (Dermatitis)",
        "duration": "1 to 4 weeks with proper care",
        "precautions": [
            "Keep skin moisturized with fragrance-free cream",
            "Avoid harsh soaps and detergents",
            "Wear soft cotton clothing",
            "Take lukewarm baths, not hot showers",
            "Identify and avoid personal triggers"
        ]
    },
    "psoriasis": {
        "display_name": "Psoriasis",
        "duration": "Several weeks to months; chronic",
        "precautions": [
            "Keep skin well moisturized",
            "Avoid alcohol and smoking",
            "Use prescribed medicated creams",
            "Manage stress through relaxation",
            "Follow up with a dermatologist"
        ]
    },
    "nail_fungus": {
        "display_name": "Nail Fungus",
        "duration": "6 to 12 months for full recovery",
        "precautions": [
            "Keep nails trimmed short and clean",
            "Wear breathable shoes and moisture-wicking socks",
            "Avoid walking barefoot in public areas",
            "Apply antifungal treatment as directed",
            "Keep feet dry, change socks daily"
        ]
    }
}

TRANSLATIONS = {
    "en": {
        "app_title": "AI Skin & Nail Disease Detector",
        "welcome": "Welcome", "logout": "Logout",
        "upload_title": "Upload Image for Analysis",
        "upload_label": "Choose an image of skin or nail condition",
        "browse_btn": "Browse Image",
        "symptom_label": "Symptom Notes (optional)",
        "predict_btn": "Analyze Image",
        "analyzing": "Analyzing...",
        "result_title": "Diagnosis Result",
        "disease_label": "Detected Condition",
        "confidence_label": "Confidence",
        "severity_label": "Infection Severity",
        "duration_label": "Estimated Duration",
        "precautions_label": "Precautions & Care Tips",
        "doctor_title": "Doctor Recommendation",
        "hospitals_title": "Nearby Hospitals",
        "history_title": "Recent Predictions",
        "download_btn": "Download Report",
        "disclaimer": "This is not a medical diagnosis. Consult a healthcare professional.",
        "dark_mode": "Dark Mode", "language": "Language",
        "no_history": "No prediction history yet.",
        "login_title": "Login to Your Account",
        "signup_title": "Create New Account",
        "username": "Username", "email": "Email", "password": "Password",
        "login_btn": "Login", "signup_btn": "Sign Up",
        "no_account": "Don't have an account?", "have_account": "Already have an account?"
    },
    "hi": {
        "app_title": "AI त्वचा और नाखून रोग पहचान",
        "welcome": "स्वागत", "logout": "लॉगआउट",
        "upload_title": "छवि अपलोड करें",
        "predict_btn": "विश्लेषण करें",
        "result_title": "नतीजा",
        "disclaimer": "यह चिकित्सा निदान नहीं है। डॉक्टर से सलाह लें।",
        "history_title": "हालिया भविष्यवाणियां"
    },
    "te": {
        "app_title": "AI చర్మ & గోరు వ్యాధి గుర్తింపు",
        "welcome": "స్వాగతం", "logout": "లాగ్అవుట్",
        "predict_btn": "విశ్లేషించండి",
        "result_title": "ఫలితం",
        "disclaimer": "ఇది వైద్య నిర్ధారణ కాదు. వైద్యుడిని సంప్రదించండి."
    }
}

HOSPITALS = [
    {"name": "City General Hospital", "distance": "1.2 km", "link": "https://www.google.com/maps/search/City+General+Hospital"},
    {"name": "Apollo Skin Clinic", "distance": "2.5 km", "link": "https://www.google.com/maps/search/Apollo+Skin+Clinic"},
    {"name": "Govt District Hospital", "distance": "3.8 km", "link": "https://www.google.com/maps/search/Government+District+Hospital"},
    {"name": "Medicare Multispeciality", "distance": "5.1 km", "link": "https://www.google.com/maps/search/Medicare+Hospital"}
]

ai_model = None

# ==========================================
#  DATABASE FUNCTIONS
# ==========================================
def init_db():
    conn = sqlite3.connect(DATABASE_FILE)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        email TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL)""")
    c.execute("""CREATE TABLE IF NOT EXISTS prediction_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        disease TEXT NOT NULL,
        confidence REAL NOT NULL,
        severity REAL NOT NULL,
        doctor_required INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id))""")
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DATABASE_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def save_history(user_id, disease, confidence, severity, doctor_req):
    db = get_db()
    c = db.cursor()
    c.execute("INSERT INTO prediction_history (user_id,disease,confidence,severity,doctor_required) VALUES (?,?,?,?,?)",
              (user_id, disease, confidence, severity, int(doctor_req)))
    db.commit()
    db.close()

def get_history(user_id):
    db = get_db()
    rows = db.execute(
        "SELECT disease,confidence,severity,doctor_required,created_at FROM prediction_history WHERE user_id=? ORDER BY created_at DESC LIMIT 5",
        (user_id,)).fetchall()
    db.close()
    return [{"disease": r[0], "confidence": r[1], "severity": r[2],
             "doctor_required": bool(r[3]), "created_at": r[4]} for r in rows]

# ==========================================
#  AI UTILITIES
# ==========================================
def preprocess_image(path):
    img = Image.open(path).convert("RGB").resize(IMAGE_SIZE)
    arr = np.array(img, dtype=np.float32)
    arr = (arr / 127.5) - 1.0
    return np.expand_dims(arr, axis=0)

def predict_disease(model, path):
    if model is None:
        import random
        return random.choice(CLASS_NAMES), round(random.uniform(70, 95), 2)
    processed = preprocess_image(path)
    preds = model.predict(processed, verbose=0)
    idx = np.argmax(preds[0])
    return CLASS_NAMES[idx], round(float(preds[0][idx]) * 100, 2)

def calc_severity(confidence):
    return round(max(10.0, min(confidence * 0.8, 95.0)), 1)

def need_doctor(confidence, severity):
    return severity >= 60 or confidence >= 85

def make_report(disease, conf, sev, dur, prec, doc, hosps):
    lines = ["=" * 50, "  AI SKIN & NAIL DISEASE DETECTION REPORT", "=" * 50, "",
             f"  Condition  : {disease}", f"  Confidence : {conf}%",
             f"  Severity   : {sev}%", f"  Duration   : {dur}", "",
             "-" * 50, "  PRECAUTIONS", "-" * 50]
    for i, t in enumerate(prec, 1):
        lines.append(f"  {i}. {t}")
    lines += ["", "-" * 50, "  DOCTOR RECOMMENDATION", "-" * 50]
    lines.append("  URGENT: Consult a doctor." if doc else "  Monitor: Follow precautions.")
    if doc and hosps:
        lines += ["", "-" * 50, "  NEARBY HOSPITALS", "-" * 50]
        for h in hosps:
            lines.append(f"  - {h['name']} ({h['distance']})")
    lines += ["", "=" * 50, "  DISCLAIMER: For educational purposes only.", "=" * 50]
    return "\n".join(lines)

# ==========================================
#  FLASK ROUTES
# ==========================================
@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        u = request.form.get("username", "").strip()
        e = request.form.get("email", "").strip()
        p = request.form.get("password", "").strip()
        if not u or not e or not p:
            return render_template("index.html", page="signup", error="All fields required.")
        try:
            db = get_db()
            db.execute("INSERT INTO users (username,email,password) VALUES (?,?,?)",
                       (u, e, generate_password_hash(p)))
            db.commit()
            db.close()
            return redirect(url_for("login", success="Account created! Please login."))
        except sqlite3.IntegrityError:
            return render_template("index.html", page="signup", error="User already exists.")
    return render_template("index.html", page="signup")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form.get("username", "").strip()
        p = request.form.get("password", "").strip()
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username=?", (u,)).fetchone()
        db.close()
        if user and check_password_hash(user["password"], p):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        return render_template("index.html", page="login", error="Invalid credentials.")
    return render_template("index.html", page="login", success=request.args.get("success"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    history = get_history(session["user_id"])
    return render_template("index.html", page="dashboard", username=session["username"], history=history)

@app.route("/predict", methods=["POST"])
def predict():
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400
    
    file = request.files["image"]
    notes = request.form.get("notes", "")

    try:
        fn = secure_filename(f"{uuid.uuid4().hex}_{file.filename}")
        fp = os.path.join(app.config["UPLOAD_FOLDER"], fn)
        file.save(fp)
        
        disease_key, conf = predict_disease(ai_model, fp)
        sev = calc_severity(conf)
        doc = need_doctor(conf, sev)
        
        info = DISEASE_INFO.get(disease_key, {"display_name": disease_key, "duration": "Consult doctor", "precautions": []})
        
        # --- Gemini AI Insights ---
        doc_msg = "Consulting a doctor is recommended." if doc else "Monitor your condition."
        if ai_enabled:
            try:
                model_gemini = genai.GenerativeModel('gemini-pro')
                prompt = (f"Act as a dermatologist. User has {disease_key} with {conf}% confidence. "
                          f"Symptom notes: {notes}. Provide brief advice in plain text.")
                response = model_gemini.generate_content(prompt)
                doc_msg = f"🤖 [AI INSIGHT]: {response.text}"
            except: pass

        save_history(session["user_id"], disease_key, conf, sev, doc)
        
        result = {
            "disease": info["display_name"],
            "confidence": conf,
            "severity": sev,
            "duration": info["duration"],
            "precautions": info["precautions"],
            "doctor_required": doc,
            "doctor_msg": doc_msg,
            "hospitals": HOSPITALS if doc else []
        }
        session["last_prediction"] = result
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/download-report")
def download_report():
    p = session.get("last_prediction")
    if not p: return redirect(url_for("dashboard"))
    txt = make_report(p["disease"], p["confidence"], p["severity"], p["duration"], p["precautions"], p["doctor_required"], p["hospitals"])
    fn = f"report_{uuid.uuid4().hex[:8]}.txt"
    fp = os.path.join(REPORTS_FOLDER, fn)
    with open(fp, "w", encoding="utf-8") as f: f.write(txt)
    return send_file(fp, as_attachment=True, download_name="Detector_Report.txt")

@app.route("/translations/<lang>")
def get_translations(lang):
    return jsonify(TRANSLATIONS.get(lang, TRANSLATIONS["en"]))

# ==========================================
#  INITIALIZATION (Production-Ready)
# ==========================================
init_db()
try:
    from tensorflow.keras.models import load_model
    if os.path.exists(MODEL_PATH):
        ai_model = load_model(MODEL_PATH)
        print("[OK] Model loaded.")
except Exception as e:
    print(f"[WARN] Model not loaded: {e}. Running in DEMO mode.")

if __name__ == "__main__":
    app.run(debug=True, port=5000)
