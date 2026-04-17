# =============================================================================
# train_model.py - Train MobileNetV2 on skin/nail disease dataset
# =============================================================================
# DATASET INSTRUCTIONS:
# 1. Go to Kaggle and search for any of these datasets:
#    - "Skin Disease Image Dataset" or "DermNet Dataset"
#    - "Nail Fungus Dataset"
# 2. Download and extract images into this folder structure:
#    dataset/
#      acne/         (put all acne images here)
#      eczema/       (put all eczema images here)
#      psoriasis/    (put all psoriasis images here)
#      nail_fungus/  (put all nail fungus images here)
# 3. Minimum ~100 images per class is recommended for decent accuracy
# 4. After placing images, run: python train_model.py
# =============================================================================

import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint

# ─── Configuration ───────────────────────────────────────────────────────────
DATASET_DIR   = "dataset"          # root dataset folder
MODEL_SAVE    = "model/model.h5"   # output model path
IMG_SIZE      = (224, 224)         # MobileNetV2 input size
BATCH_SIZE    = 32
EPOCHS        = 20
NUM_CLASSES   = 4
CLASS_NAMES   = ["acne", "eczema", "psoriasis", "nail_fungus"]

# ─── Step 1: Data Augmentation ───────────────────────────────────────────────
print("[1/4] Setting up data augmentation...")

# Training augmentation — adds variety to improve generalisation
train_datagen = ImageDataGenerator(
    rescale=1.0 / 255,           # normalise pixel values to [0, 1]
    rotation_range=20,           # randomly rotate images ±20°
    horizontal_flip=True,        # flip images left-right randomly
    zoom_range=0.15,             # random zoom in/out
    brightness_range=[0.8, 1.2], # random brightness adjustment
    width_shift_range=0.1,       # slight horizontal shift
    height_shift_range=0.1,      # slight vertical shift
    shear_range=0.1,             # slight shear transformation
    validation_split=0.2         # 20% of data used for validation
)

# Validation data — only rescale, no augmentation
val_datagen = ImageDataGenerator(
    rescale=1.0 / 255,
    validation_split=0.2
)

# Load training images from disk
train_generator = train_datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode="categorical",  # one-hot encoded labels
    subset="training",
    shuffle=True
)

# Load validation images from disk
validation_generator = val_datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    subset="validation",
    shuffle=False
)

print(f"   Training samples  : {train_generator.samples}")
print(f"   Validation samples: {validation_generator.samples}")
print(f"   Classes found     : {train_generator.class_indices}")

# ─── Step 2: Build Model (Transfer Learning) ─────────────────────────────────
print("\n[2/4] Building MobileNetV2 model...")

# Load MobileNetV2 pretrained on ImageNet — skip the top classification layers
base_model = MobileNetV2(
    weights="imagenet",
    include_top=False,
    input_shape=(224, 224, 3)
)

# Freeze base model weights — we only train our custom layers initially
base_model.trainable = False

# Add custom classification head
x = base_model.output
x = GlobalAveragePooling2D()(x)          # reduce spatial dimensions
x = Dense(256, activation="relu")(x)    # fully-connected layer
x = Dropout(0.4)(x)                     # dropout to prevent overfitting
x = Dense(128, activation="relu")(x)    # second FC layer
x = Dropout(0.3)(x)
output = Dense(NUM_CLASSES, activation="softmax")(x)  # 4-class output

model = Model(inputs=base_model.input, outputs=output)

# ─── Step 3: Compile & Train ─────────────────────────────────────────────────
print("\n[3/4] Compiling and training model...")

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

# Callbacks — stop early if no improvement, save best model
callbacks = [
    EarlyStopping(
        monitor="val_accuracy",
        patience=5,
        restore_best_weights=True,
        verbose=1
    ),
    ModelCheckpoint(
        MODEL_SAVE,
        monitor="val_accuracy",
        save_best_only=True,
        verbose=1
    )
]

# Phase 1: Train only the custom head
history = model.fit(
    train_generator,
    epochs=EPOCHS,
    validation_data=validation_generator,
    callbacks=callbacks,
    verbose=1
)

# Phase 2: Fine-tune — unfreeze last 30 layers of MobileNetV2
print("\n   Fine-tuning last 30 layers of MobileNetV2...")
base_model.trainable = True
for layer in base_model.layers[:-30]:
    layer.trainable = False  # keep early layers frozen

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),  # lower LR for fine-tuning
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

history_fine = model.fit(
    train_generator,
    epochs=10,
    validation_data=validation_generator,
    callbacks=callbacks,
    verbose=1
)

# ─── Step 4: Save Model ───────────────────────────────────────────────────────
print("\n[4/4] Saving model...")
os.makedirs("model", exist_ok=True)
model.save(MODEL_SAVE)
print(f"   ✅ Model saved to {MODEL_SAVE}")

# Print final accuracy
val_loss, val_acc = model.evaluate(validation_generator, verbose=0)
print(f"\n   Final Validation Accuracy: {val_acc * 100:.2f}%")
print(f"   Final Validation Loss    : {val_loss:.4f}")
print("\n   Training complete! Run 'python app.py' to start the web server.")
