from flask import Flask, render_template, Response
import cv2
import mediapipe as mp
import time
import threading
import os
from playsound import playsound

app = Flask(__name__)

# Webcam
camera = cv2.VideoCapture(0)

# MediaPipe Face Mesh
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh()

# Cảnh báo
ALERT_TIME = 1.5
eye_closed_start = None
alarm_playing = False

last_capture_time = 0

current_status = "NORMAL"
detection_enabled = True
# Hàm phát âm thanh
def play_alarm():
    global alarm_playing

    if not alarm_playing:
        alarm_playing = True

        try:
            playsound("alarm.mp3")
        except:
            pass

        alarm_playing = False

def save_history(message):

    current_time = time.strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with open(
        "history.txt",
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            f"{current_time} - {message}\n"
        )

def get_history():

    try:

        with open(
            "history.txt",
            "r",
            encoding="utf-8"
        ) as file:

            lines = file.readlines()

            return lines[-10:]

    except:

        return []

def generate_frames():

    global eye_closed_start
    global last_capture_time
    global current_status
    global detection_enabled

    while True:

        success, frame = camera.read()

        if not success:
            break

        # Lật ảnh như gương
        frame = cv2.flip(frame, 1)

        # Chuyển sang RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Chỉ xử lý AI khi bật Detection
        if detection_enabled:

            results = face_mesh.process(rgb_frame)

            h, w, _ = frame.shape

            if results.multi_face_landmarks:

                for face_landmarks in results.multi_face_landmarks:

                    # Điểm mắt trên và dưới
                    top = face_landmarks.landmark[159]
                    bottom = face_landmarks.landmark[145]

                    top_x = int(top.x * w)
                    top_y = int(top.y * h)

                    bottom_x = int(bottom.x * w)
                    bottom_y = int(bottom.y * h)

                    # Khoảng cách mắt
                    eye_distance = abs(top_y - bottom_y)

                    # Vẽ điểm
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

                        if eye_closed_start is None:
                            eye_closed_start = time.time()

                        elapsed = time.time() - eye_closed_start

                        cv2.putText(
                            frame,
                            f"Timer: {elapsed:.1f}s",
                            (30, 90),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            1,
                            (0, 255, 255),
                            2
                        )

                        if elapsed >= ALERT_TIME:

                            current_status = "DROWSY"

                            cv2.putText(
                                frame,
                                "DROWSINESS ALERT!",
                                (60, 140),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                1,
                                (0, 0, 255),
                                3
                            )

                            current_time = time.time()

                            if current_time - last_capture_time > 5:

                                filename = f"static/captures/capture_{int(current_time)}.jpg"

                                cv2.imwrite(filename, frame)

                                save_history(
                                    f"IMAGE CAPTURED: {filename}"
                                )

                                last_capture_time = current_time

                                print("Image saved:", filename)

                            save_history("DROWSINESS ALERT")

                            threading.Thread(
                                target=play_alarm,
                                daemon=True
                            ).start()

                    else:
                        eye_closed_start = None
                        current_status = "NORMAL"

        else:

            current_status = "STOPPED"

            cv2.putText(
                frame,
                "DETECTION STOPPED",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                2
            )

        # Encode frame
        ret, buffer = cv2.imencode('.jpg', frame)

        frame = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' +
            frame +
            b'\r\n'
        )

def get_captures():

    folder = "static/captures"

    files = []

    if os.path.exists(folder):

        files = os.listdir(folder)

        files.sort(reverse=True)

    return files[:6]

@app.route('/')
def index():

    history = get_history()

    captures = get_captures()

    return render_template(
    'index.html',
    history=history,
    captures=captures,
    status=current_status
)


@app.route('/video_feed')
def video_feed():
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )

@app.route('/capture')
def capture():

    success, frame = camera.read()

    if success:

        filename = f"static/captures/manual_{int(time.time())}.jpg"

        cv2.imwrite(filename, frame)

        save_history("MANUAL CAPTURE")

    return "OK"

@app.route('/clear_history')
def clear_history():

    with open(
        "history.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write("")

    return "OK"

@app.route('/start_detection')
def start_detection():

    global detection_enabled

    detection_enabled = True

    return "OK"

@app.route('/stop_detection')
def stop_detection():

    global detection_enabled

    detection_enabled = False

    return "OK"

if __name__ == "__main__":
    app.run(debug=True)