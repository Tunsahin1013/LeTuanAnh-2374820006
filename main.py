import cv2
import mediapipe as mp
import time
from playsound import playsound
import threading

# MediaPipe Face Mesh
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh()

# Webcam
cap = cv2.VideoCapture(0)

# Biến kiểm tra thời gian nhắm mắt
eye_closed_start = None

# Số giây để cảnh báo
ALERT_TIME = 1.5

# Kiểm tra âm thanh đang phát
alarm_playing = False

# Hàm phát âm thanh
def play_alarm():
    global alarm_playing

    if not alarm_playing:
        alarm_playing = True

        playsound("alarm.mp3")

        alarm_playing = False

while True:
    ret, frame = cap.read()

    if not ret:
        break

    # Lật ảnh như gương
    frame = cv2.flip(frame, 1)

    # Chuyển sang RGB
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Detect khuôn mặt
    results = face_mesh.process(rgb_frame)

    h, w, _ = frame.shape

    if results.multi_face_landmarks:
        for face_landmarks in results.multi_face_landmarks:

            # Điểm mắt trên và dưới
            top = face_landmarks.landmark[159]
            bottom = face_landmarks.landmark[145]

            # Chuyển sang tọa độ thật
            top_x = int(top.x * w)
            top_y = int(top.y * h)

            bottom_x = int(bottom.x * w)
            bottom_y = int(bottom.y * h)

            # Khoảng cách mắt
            eye_distance = abs(top_y - bottom_y)

            # Vẽ điểm mắt
            cv2.circle(frame, (top_x, top_y), 5, (0, 255, 0), -1)
            cv2.circle(frame, (bottom_x, bottom_y), 5, (0, 255, 0), -1)

            # Hiển thị khoảng cách mắt
            cv2.putText(
                frame,
                f"Eye Distance: {eye_distance}",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            # Nếu mắt nhắm
            if eye_distance < 12:

                # Bắt đầu đếm thời gian
                if eye_closed_start is None:
                    eye_closed_start = time.time()

                elapsed = time.time() - eye_closed_start

                # Nếu nhắm quá lâu
                if elapsed >= ALERT_TIME:

                    # Hiện cảnh báo
                    cv2.putText(
                        frame,
                        "DROWSINESS ALERT!",
                        (100, 100),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 0, 255),
                        3
                    )

                    # Phát âm thanh
                    threading.Thread(target=play_alarm).start()

            else:
                # Reset thời gian nếu mở mắt
                eye_closed_start = None

    # Hiển thị cửa sổ
    cv2.imshow("Driver Fatigue Detection", frame)

    # Nhấn q để thoát
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Giải phóng webcam
cap.release()
cv2.destroyAllWindows()