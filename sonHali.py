
import cv2
import mediapipe as mp
import numpy as np
import time
import csv
from ultralytics import YOLO

# models and setup
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)

# YOLO
smoke_model = YOLO("cigarette_model.pt")

cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)

risk_score = 0
last_log = time.time()

# functions
def smoking_detection(frame):
    """ Frame üzerinde sigara tespiti yapar ve durum döner. """
    result = smoke_model(frame, verbose=False)
    
    class_id = result[0].probs.top1
    confidence = float(result[0].probs.top1conf)
    label = result[0].names[class_id]

    if label == "smoking" and confidence > 0.7:
        return "SIGARA VAR"
    else:
        return "SIGARA YOK"

# csv header setup
with open("operator_log.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "time",
        "attention_status",
        "smoke_status",
        "risk_score",
        "pitch",
        "yaw"
    ])

# main loop
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = face_mesh.process(rgb)

    # default
    attention_status = "NO FACE"
    pitch = 0
    yaw = 0
    x_min, y_min, x_max, y_max = 0, 0, 0, 0

    # headpose
    if result.multi_face_landmarks:
        face_landmarks = result.multi_face_landmarks[0]

        # Bounding Box Koordinat Hesaplamaları
        x_coords = [int(lm.x * w) for lm in face_landmarks.landmark]
        y_coords = [int(lm.y * h) for lm in face_landmarks.landmark]

        padding = 10
        x_min = max(0, min(x_coords) - padding)
        y_min = max(0, min(y_coords) - padding)
        x_max = min(w, max(x_coords) + padding)
        y_max = min(h, max(y_coords) + padding)

        # landmarks
        face_2d = []
        landmark_indices = [1, 33, 263, 61, 291, 152]

        for idx in landmark_indices:
            lm = face_landmarks.landmark[idx]
            face_2d.append([int(lm.x * w), int(lm.y * h)])

        face_2d = np.array(face_2d, dtype=np.float64)

        face_3d = np.array([
            [0.0, 0.0, 0.0],            
            [-225.0, 170.0, -135.0],    
            [225.0, 170.0, -135.0],     
            [-150.0, -150.0, -125.0],   
            [150.0, -150.0, -125.0],    
            [0.0, -330.0, -65.0]        
        ], dtype=np.float64)

        focal_length = w
        cam_matrix = np.array([
            [focal_length, 0, w / 2],
            [0, focal_length, h / 2],
            [0, 0, 1]
        ])
        dist_matrix = np.zeros((4, 1))

        success, rot_vec, trans_vec = cv2.solvePnP(
            face_3d, face_2d, cam_matrix, dist_matrix
        )

        if success:
            rmat, _ = cv2.Rodrigues(rot_vec)
            pitch = np.arcsin(-rmat[2, 0]) * 180 / np.pi
            yaw = np.arctan2(rmat[1, 0], rmat[0, 0]) * 180 / np.pi

            # tresholds
            if abs(yaw) < 35 and (-20 < pitch < 20):
                attention_status = "FOCUS"
                box_color = (0, 255, 0)
            else:
                attention_status = "DISTRACTED"
                box_color = (0, 0, 255)

            # face box
            cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), box_color, 2)

    # model
    smoke_status = smoking_detection(frame)

    # risk score
    # score points
    if attention_status == "FOCUS":
        risk_score = max(0, risk_score - 1)
    elif attention_status == "DISTRACTED":
        risk_score = min(100, risk_score + 2)
    elif attention_status == "NO FACE":
        risk_score = min(100, risk_score + 4)

    # cigarette points
    if smoke_status == "SIGARA VAR":
        risk_score = min(100, risk_score + 10)

    # risk status
    if risk_score < 30 and smoke_status == "SIGARA YOK":
        level = "FOCUS"
        ui_color = (0, 255, 0)
    elif risk_score < 70 and smoke_status == "SIGARA YOK":
        level = "WARNING"
        ui_color = (0, 255, 255)
    else:
        level = "RISK"
        ui_color = (0, 0, 255)

    # webcam dashboard
    cv2.putText(frame, f"ATTENTION: {attention_status}", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, ui_color, 2)
    
    # cigarette
    smoke_color = (0, 0, 255) if smoke_status == "SIGARA VAR" else (0, 255, 0)
    cv2.putText(frame, f"SMOKE: {smoke_status}", (30, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.8, smoke_color, 2)
    
    cv2.putText(frame, f"LEVEL: {level}", (30, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.8, ui_color, 2)
    cv2.putText(frame, f"RISK SCORE: {risk_score}", (30, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.8, ui_color, 2)
    
    # angles
    cv2.putText(frame, f"PITCH: {int(pitch)}", (30, 210), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(frame, f"YAW: {int(yaw)}", (30, 245), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    # logging
    current_time = time.time()
    if current_time - last_log > 1:
        with open("operator_log.csv", "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                time.strftime("%H:%M:%S"),
                attention_status,
                smoke_status,
                risk_score,
                round(pitch, 2),
                round(yaw, 2)
            ])
        last_log = current_time

    # show on screen
    cv2.imshow("Industry 4.0 - Operator Safety & Attention Monitor", frame)

    # exit with esc
    if cv2.waitKey(1) & 0xFF == 27:
        break

# cleanup
cap.release()
cv2.destroyAllWindows()