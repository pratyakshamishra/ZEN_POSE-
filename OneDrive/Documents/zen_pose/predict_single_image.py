# predict_single_image.py
import cv2
import mediapipe as mp
import numpy as np
import joblib
import sys
import os

MODEL_PATH = "model.pkl"   # your saved model
if not os.path.exists(MODEL_PATH):
    print("Model not found:", MODEL_PATH)
    sys.exit(1)

# image path from argument or default test image
if len(sys.argv) > 1:
    img_path = sys.argv[1]
else:
    img_path = "test.jpg"   # change this to any image in your dataset

model = joblib.load(MODEL_PATH)
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(static_image_mode=True)

img = cv2.imread(img_path)
if img is None:
    print("Could not read image:", img_path)
    sys.exit(1)

rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
res = pose.process(rgb)

if not res.pose_landmarks:
    print("No pose detected in image.")
    sys.exit(0)

row = []
for lm in res.pose_landmarks.landmark:
    row += [lm.x, lm.y, lm.z]

X = np.array(row).reshape(1, -1)
pred = model.predict(X)[0]
print("Predicted Pose:", pred)

# show image with label
cv2.putText(img, f"Pred: {pred}", (10,40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
cv2.imshow("Prediction", img)
cv2.waitKey(0)
cv2.destroyAllWindows()
 