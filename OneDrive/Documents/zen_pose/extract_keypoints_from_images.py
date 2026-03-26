import os
import csv
import cv2
import mediapipe as mp

DATASET_DIR = "dataset/DATASET"   # <-- IMPORTANT
OUTPUT_CSV = "data/keypoints.csv"

mp_pose = mp.solutions.pose
pose = mp_pose.Pose(static_image_mode=True)

header_written = False

with open(OUTPUT_CSV, mode="w", newline="") as file:
    writer = csv.writer(file)

    # Loop through TRAIN folders only
    train_folder = os.path.join(DATASET_DIR, "TRAIN")

    for label in os.listdir(train_folder):

        label_path = os.path.join(train_folder, label)
        if not os.path.isdir(label_path):
            continue

        for img_name in os.listdir(label_path):

            img_path = os.path.join(label_path, img_name)
            img = cv2.imread(img_path)

            if img is None:
                continue

            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            results = pose.process(img_rgb)

            if results.pose_landmarks:

                keypoints = []
                for lm in results.pose_landmarks.landmark:
                    keypoints.extend([lm.x, lm.y, lm.z])

                if not header_written:
                    header = []
                    for i in range(len(keypoints)):
                        header.append(f"k{i}")
                    header.append("label")
                    writer.writerow(header)
                    header_written = True

                keypoints.append(label)
                writer.writerow(keypoints)

print("Keypoints extracted successfully!")

