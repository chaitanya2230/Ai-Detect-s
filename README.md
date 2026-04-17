# 🧬 AI-Based Skin & Nail Disease Detection Web App

A B.Tech Final Year Project built with **Flask + MobileNetV2 + HTML/CSS/JS**.

---

## 📁 Project Structure

```
nails/
├── app.py                  # Flask backend (main server)
├── train_model.py          # AI model training script
├── disease_info.json       # Disease database (duration + precautions)
├── users.json              # Auto-created user accounts (JSON-based auth)
├── requirements.txt        # Python dependencies
│
├── model/
│   └── model.h5            # Trained model (generated after training)
│
├── dataset/                # ← Place your dataset here
│   ├── acne/
│   ├── eczema/
│   ├── psoriasis/
│   └── nail_fungus/
│
├── translations/
│   ├── en.json             # English
│   ├── hi.json             # Hindi
│   └── te.json             # Telugu
│
├── templates/
│   ├── login.html
│   ├── signup.html
│   └── index.html          # Main detection page
│
├── static/
│   ├── css/
│   │   ├── auth.css        # Login/Signup styles
│   │   └── main.css        # Main page styles
│   └── js/
│       ├── lang.js         # Multi-language support
│       ├── voice.js        # Voice input (Web Speech API)
│       └── main.js         # Upload, predict, result display
│
└── uploads/                # Temp folder for uploaded images
```

---

## 📥 Step 1: Download Dataset from Kaggle

### Option A — Using Kaggle CLI (Recommended)
```bash
# 1. Install Kaggle CLI
pip install kaggle

# 2. Download your API key from: https://www.kaggle.com/account
#    Place kaggle.json in: C:\Users\<YourName>\.kaggle\kaggle.json

# 3. Download a skin disease dataset (example datasets):
kaggle datasets download -d shubhamgoel27/dermnet
kaggle datasets download -d andrewmvd/isic-2019

# For nail fungus specifically:
kaggle datasets download -d utkarshsaxenadn/nail-disease-detection
```

### Option B — Manual Download
1. Go to [https://www.kaggle.com/datasets](https://www.kaggle.com/datasets)
2. Search: **"skin disease image dataset"** or **"nail fungus detection"**
3. Download and unzip

### Placing Images
After downloading, sort images into the correct folders:
```
dataset/
  acne/         ← All acne images here (min 100 images)
  eczema/       ← All eczema images here
  psoriasis/    ← All psoriasis images here
  nail_fungus/  ← All nail fungus images here
```
> ✅ Minimum **100 images per class** recommended. More is better!

---

## 🛠️ Step 2: Set Up Python Environment

```bash
# Create a virtual environment (recommended)
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## 🤖 Step 3: Train the AI Model

> Skip this step if you already have `model/model.h5`

```bash
python train_model.py
```

Training takes **10–30 minutes** depending on your hardware and dataset size.  
Final model is saved to `model/model.h5`.

> 💡 **No GPU?** Training still works on CPU but will be slower.  
> Add `os.environ["CUDA_VISIBLE_DEVICES"] = "-1"` at the top of `train_model.py` to force CPU.

---

## 🚀 Step 4: Run the Web Application

```bash
python app.py
```

Open your browser and go to: **http://127.0.0.1:5000**

> ⚠️ If `model.h5` is not found, the app runs in **Demo Mode** — it returns simulated random results so you can still test the UI.

---

## ✅ Features

| Feature | Details |
|---|---|
| 🤖 AI Detection | MobileNetV2 with transfer learning |
| 🔐 Authentication | Signup / Login / Logout with SHA-256 hashed passwords |
| 🌐 Multi-Language | English, Hindi, Telugu |
| 🎤 Voice Input | Web Speech API (Chrome recommended) |
| 📊 Confidence % | Animated confidence bar |
| 📋 Disease Info | Duration + Precautions from JSON database |
| ⚠️ Disclaimer | Medical disclaimer on all results |
| 📱 Responsive | Works on mobile and desktop |
| 🎨 Modern UI | Dark glassmorphism design |

---

## 🔧 Common Issues

| Problem | Solution |
|---|---|
| `ModuleNotFoundError: tensorflow` | Run `pip install tensorflow` |
| `model.h5 not found` | Run `python train_model.py` first |
| Voice input not working | Use **Google Chrome** (Firefox doesn't support Web Speech fully) |
| Port 5000 in use | Change port in `app.py`: `app.run(port=5001)` |
| Dataset folder empty | See Step 1 above for dataset download instructions |

---

## 📊 Model Architecture

```
Input (224×224×3)
    ↓
MobileNetV2 (pretrained ImageNet — frozen initially)
    ↓
GlobalAveragePooling2D
    ↓
Dense(256, ReLU)  →  Dropout(0.4)
    ↓
Dense(128, ReLU)  →  Dropout(0.3)
    ↓
Dense(4, Softmax)   ← 4 disease classes
```

**Training Strategy:**
1. Phase 1 — Freeze MobileNetV2, train custom head (20 epochs)
2. Phase 2 — Fine-tune last 30 layers with lower learning rate (10 epochs)

---

## ⚠️ Disclaimer

> This application is intended for **educational purposes only**.  
> It is **NOT** a substitute for professional medical advice, diagnosis, or treatment.  
> Always consult a licensed dermatologist for proper medical care.

---

*B.Tech Final Year Project — AI/ML + Full Stack Web Development*
