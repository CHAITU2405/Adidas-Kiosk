import cv2
import mediapipe as mp
import numpy as np

mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

calibration_done = False
reference_pixel_height = None
reference_height_cm = None

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(frame_rgb)

    pixel_height = None
    if results.pose_landmarks:
        landmarks = results.pose_landmarks.landmark

        head = landmarks[mp_pose.PoseLandmark.NOSE]
        left_ankle = landmarks[mp_pose.PoseLandmark.LEFT_ANKLE]
        right_ankle = landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE]

        h, w, _ = frame.shape

        head_y = int(head.y * h)
        ankle_y = int((left_ankle.y + right_ankle.y) / 2 * h)

        pixel_height = abs(ankle_y - head_y)

        mp_draw.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

    key = cv2.waitKey(1) & 0xFF

    if not calibration_done:
        if pixel_height is not None:
            cv2.putText(frame,
                        "Calibration: Stand still. Press 'c' to capture reference height",
                        (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 255),
                        2)
            if key == ord('c'):
                reference_pixel_height = pixel_height
                try:
                    reference_height_cm = float(input("Enter the known height in cm: "))
                    calibration_done = True
                    print(f"Calibration complete. Reference height: {reference_height_cm} cm")
                except ValueError:
                    print("Invalid input. Please enter a number.")
        else:
            cv2.putText(frame,
                        "Calibration: No person detected. Stand in frame.",
                        (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 0, 255),
                        2)
    else:
        if pixel_height is not None:
            estimated_height = (pixel_height / reference_pixel_height) * reference_height_cm
            cv2.putText(frame,
                        f"Estimated Height: {int(estimated_height)} cm",
                        (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 255, 0),
                        2)
        else:
            cv2.putText(frame,
                        "Measurement: No person detected.",
                        (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 0, 255),
                        2)

    cv2.imshow("Height Detection", frame)

    if key == 27:  # ESC to exit
        break

cap.release()
cv2.destroyAllWindows()