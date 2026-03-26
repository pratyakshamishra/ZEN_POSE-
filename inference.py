import cv2
import mediapipe as mp
import numpy as np
import joblib
import os
import time
import random

# ---------------- VOICE ----------------
try:
    import pyttsx3
    engine = pyttsx3.init()
    engine.setProperty('rate', 150)
    VOICE = True
except:
    VOICE = False

last_speak = 0

# ---------------- MODEL ----------------
model = joblib.load("model.pkl")

# ---------------- MEDIAPIPE ----------------
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
pose = mp_pose.Pose()

# ---------------- CAMERA ----------------
cap = cv2.VideoCapture(0)

# ---------------- ANGLE FUNCTION ----------------
def calculate_angle(a,b,c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - \
              np.arctan2(a[1]-b[1], a[0]-b[0])

    angle = np.abs(radians*180.0/np.pi)
    if angle > 180:
        angle = 360-angle

    return angle

# ---------------- GET IMAGE ----------------
def get_pose_image(pose_name):
    folder = f"dataset/DATASET/TEST/{pose_name.lower()}"
    if not os.path.exists(folder):
        return np.zeros((400,400,3), dtype=np.uint8)

    img_name = random.choice(os.listdir(folder))
    img = cv2.imread(os.path.join(folder, img_name))
    return cv2.resize(img, (400,400))

# ---------------- LOOP ----------------
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.resize(frame, (400,400))

    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(image)
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    feedback = "Detecting..."
    pred = "Unknown"
    color = (255,255,255)

    try:
        landmarks = results.pose_landmarks.landmark

        # ---------------- EXTRACT KEYPOINTS ----------------
        row = []
        for lm in landmarks:
            row.extend([lm.x, lm.y, lm.z])

        X = np.array(row).reshape(1,-1)

        # ---------------- PREDICT ----------------
        pred = model.predict(X)[0]

        # ---------------- ANGLES ----------------
        shoulder = [landmarks[11].x, landmarks[11].y]
        elbow = [landmarks[13].x, landmarks[13].y]
        wrist = [landmarks[15].x, landmarks[15].y]

        hip = [landmarks[23].x, landmarks[23].y]
        knee = [landmarks[25].x, landmarks[25].y]
        ankle = [landmarks[27].x, landmarks[27].y]

        arm_angle = calculate_angle(shoulder, elbow, wrist)
        leg_angle = calculate_angle(hip, knee, ankle)

        # ---------------- FEEDBACK LOGIC ----------------
        if pred.lower() == "tree":

            if arm_angle < 140:
                feedback = "Raise your arms"
                color = (0,0,255)

            elif leg_angle > 120:
                feedback = "Lift your leg"
                color = (0,0,255)

            else:
                feedback = "Perfect Tree Pose"
                color = (0,255,0)

        elif pred.lower() == "goddess":

            if leg_angle > 100:
                feedback = "Bend your knees"
                color = (0,0,255)

            else:
                feedback = "Good Goddess Pose"
                color = (0,255,0)

        else:
            feedback = f"Doing {pred}"
            color = (255,255,0)

        # ---------------- VOICE ----------------
        if VOICE and time.time() - last_speak > 3:
            engine.say(feedback)
            engine.runAndWait()
            last_speak = time.time()

    except:
        pass

    # ---------------- LOAD IMAGE ----------------
    pose_img = get_pose_image(pred)

    # ---------------- TEXT ----------------
    cv2.putText(image, f'Pose: {pred}', (20,40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255),2)

    cv2.putText(image, feedback, (20,80),
                cv2.FONT_HERSHEY_SIMPLEX, 1, color,3)

    # ---------------- DRAW ----------------
    if results.pose_landmarks:
        mp_drawing.draw_landmarks(image, results.pose_landmarks,
                                  mp_pose.POSE_CONNECTIONS)

    # ---------------- COMBINE ----------------
    combined = np.hstack((image, pose_img))

    cv2.imshow("Yoga Trainer (You | Reference)", combined)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()