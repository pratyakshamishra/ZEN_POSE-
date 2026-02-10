# inference.py
import cv2
import mediapipe as mp
import numpy as np
import joblib
import os

MODEL_PATH = "model.pkl"
if not os.path.exists(MODEL_PATH):
    print("Model not found:", MODEL_PATH)
    raise SystemExit

model = joblib.load(MODEL_PATH)
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(min_detection_confidence=0.5)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Cannot open webcam")
    raise SystemExit

while True:
    ret, frame = cap.read()
    if not ret:
        break
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    res = pose.process(rgb)

    if res.pose_landmarks:
        row = []
        for p in res.pose_landmarks.landmark:
            row += [p.x, p.y, p.z]
        X = np.array(row).reshape(1, -1)
        pred = model.predict(X)[0]
        cv2.putText(frame, f"Pose: {pred}", (10,40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 3)
        mp_draw.draw_landmarks(frame, res.pose_landmarks, mp_pose.POSE_CONNECTIONS)

    cv2.imshow("Live Prediction - press q to quit", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
