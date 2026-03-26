import cv2
import mediapipe as mp
import numpy as np
import joblib
import os

# ------------------ MODEL PATH ------------------

# Try multiple locations
possible_paths = [
    "model.pkl",
    "models/model.pkl",
    "../model.pkl"
]

MODEL_PATH = None

for path in possible_paths:
    if os.path.exists(path):
        MODEL_PATH = path
        break

if MODEL_PATH is None:
    print("❌ Model not found in any location!")
    print("Checked paths:", possible_paths)
    raise SystemExit

print("✅ Model loaded from:", MODEL_PATH)

# Load model
model = joblib.load(MODEL_PATH)

# ------------------ MEDIAPIPE ------------------

mp_holistic = mp.solutions.holistic
mp_drawing = mp.solutions.drawing_utils

holistic = mp_holistic.Holistic(
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# ------------------ CAMERA ------------------

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Cannot open webcam")
    raise SystemExit

# Fullscreen window
cv2.namedWindow("Live Prediction", cv2.WINDOW_NORMAL)
cv2.setWindowProperty("Live Prediction",
                      cv2.WND_PROP_FULLSCREEN,
                      cv2.WINDOW_FULLSCREEN)

# ------------------ LOOP ------------------

while True:
    ret, frame = cap.read()
    if not ret:
        break

    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = holistic.process(image)
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    row = []

    # ------------------ LANDMARKS ------------------

    # Pose
    if results.pose_landmarks:
        for lm in results.pose_landmarks.landmark:
            row.extend([lm.x, lm.y, lm.z])
    else:
        row.extend([0] * 33 * 3)

    # Left Hand
    if results.left_hand_landmarks:
        for lm in results.left_hand_landmarks.landmark:
            row.extend([lm.x, lm.y, lm.z])
    else:
        row.extend([0] * 21 * 3)

    # Right Hand
    if results.right_hand_landmarks:
        for lm in results.right_hand_landmarks.landmark:
            row.extend([lm.x, lm.y, lm.z])
    else:
        row.extend([0] * 21 * 3)

    # ------------------ PREDICTION ------------------

    try:
        X = np.array(row).reshape(1, -1)
        pred = model.predict(X)[0]
    except Exception as e:
        pred = "Detecting..."

    # ------------------ DISPLAY TEXT ------------------

    cv2.putText(image, f'Pose: {pred}',
                (30, 70),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.5,
                (0, 255, 0),
                3)

    # ------------------ DRAW LANDMARKS ------------------

    drawing_spec = mp_drawing.DrawingSpec(
        color=(0, 255, 0),
        thickness=2,
        circle_radius=3
    )

    # Pose
    if results.pose_landmarks:
        mp_drawing.draw_landmarks(
            image,
            results.pose_landmarks,
            mp_holistic.POSE_CONNECTIONS,
            drawing_spec,
            drawing_spec
        )

    # Left Hand
    if results.left_hand_landmarks:
        mp_drawing.draw_landmarks(
            image,
            results.left_hand_landmarks,
            mp_holistic.HAND_CONNECTIONS,
            drawing_spec,
            drawing_spec
        )

    # Right Hand
    if results.right_hand_landmarks:
        mp_drawing.draw_landmarks(
            image,
            results.right_hand_landmarks,
            mp_holistic.HAND_CONNECTIONS,
            drawing_spec,
            drawing_spec
        )

    # ------------------ SHOW ------------------

    cv2.imshow("Live Prediction", image)

    # Press ESC to exit
    if cv2.waitKey(1) & 0xFF == 27:
        break

# ------------------ CLEANUP ------------------

cap.release()
cv2.destroyAllWindows()