"""
Hand Gesture Recognition Web App with Monkey Image Match.
Flask server that streams webcam with gesture detection,
and shows matching monkey images side-by-side.
"""

import cv2
import threading
import time
from flask import Flask, Response, render_template, jsonify
from gesture_detector import GestureDetector

app = Flask(__name__)

# Global state
current_state = {
    "gesture": None,
    "confidence": 0.0,
    "fps": 0,
    "active": True,
}
state_lock = threading.Lock()

# Initialize detector
detector = GestureDetector(min_detection_confidence=0.7, min_tracking_confidence=0.6)

# Gesture to monkey image file mapping
GESTURE_MONKEY_MAP = {
    "peace": "monkey_peace.png",
    "thumbs_up": "monkey_thumbsup.png",
    "open_palm": "monkey_laughing.png",
    "hang_loose": "monkey_thinking.png",
    "pointing_up": "monkey_pointing.png",
    "fist": "monkey_thinking.png",
    "monkey_pose": "monkey_laughing.png",
    "hands_up": "monkey_laughing.png",
}


def generate_frames():
    """Generate video frames with gesture detection landmarks drawn."""
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cap.set(cv2.CAP_PROP_FPS, 30)

    if not cap.isOpened():
        print("ERROR: Could not open webcam!")
        return

    prev_time = time.time()
    fps_counter = 0
    fps_display = 0

    try:
        while True:
            with state_lock:
                is_active = current_state["active"]

            if not is_active:
                time.sleep(0.1)
                # Send a black frame when paused
                black = bytearray(b'\x00' * 100)
                continue

            success, frame = cap.read()
            if not success:
                break

            # Flip frame horizontally (mirror effect)
            frame = cv2.flip(frame, 1)

            # Detect gestures
            result = detector.detect(frame)

            # Update global state
            with state_lock:
                current_state["gesture"] = result["gesture"]
                current_state["confidence"] = result["confidence"]

            # Draw hand landmarks on the camera feed (subtle visualization)
            frame = detector.draw_landmarks(frame, result)

            # Draw gesture label on the camera feed
            if result["gesture"]:
                gesture_labels = {
                    "peace": "Peace Sign",
                    "thumbs_up": "Thumbs Up",
                    "open_palm": "Open Palm",
                    "hang_loose": "Hang Loose",
                    "pointing_up": "Pointing Up",
                    "fist": "Fist",
                    "monkey_pose": "Monkey Pose!",
                    "hands_up": "Hands Up!",
                }
                label = gesture_labels.get(result["gesture"], result["gesture"])
                conf = result["confidence"]

                # Draw styled label at bottom center
                h, w = frame.shape[:2]
                text = f"{label} ({conf:.0%})"
                text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1.0, 2)[0]
                tx = (w - text_size[0]) // 2
                ty = h - 30

                # Semi-transparent background
                overlay = frame.copy()
                cv2.rectangle(overlay,
                    (tx - 15, ty - text_size[1] - 15),
                    (tx + text_size[0] + 15, ty + 15),
                    (0, 0, 0), -1)
                cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

                # Green for monkey triggers, white for others
                color = (0, 255, 100) if result["gesture"] in ("monkey_pose", "hands_up", "open_palm", "pointing_up") else (255, 255, 255)
                cv2.putText(frame, text, (tx, ty),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 2, cv2.LINE_AA)

            # FPS counter
            fps_counter += 1
            curr_time = time.time()
            if curr_time - prev_time >= 1.0:
                fps_display = fps_counter
                fps_counter = 0
                prev_time = curr_time
                with state_lock:
                    current_state["fps"] = fps_display

            # Draw FPS
            cv2.putText(frame, f"FPS: {fps_display}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            # Encode frame as JPEG
            _, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            frame_bytes = buffer.tobytes()

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
            )

    finally:
        cap.release()
        detector.release()


@app.route("/")
def index():
    """Serve the main web page."""
    return render_template("index.html")


@app.route("/video_feed")
def video_feed():
    """Stream the video feed as MJPEG."""
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame",
    )


@app.route("/status")
def status():
    """Return current gesture detection state with monkey image path."""
    with state_lock:
        state = dict(current_state)

    # Add monkey image path
    if state["gesture"] and state["gesture"] in GESTURE_MONKEY_MAP:
        state["monkey_image"] = f"/static/assets/{GESTURE_MONKEY_MAP[state['gesture']]}"
    else:
        state["monkey_image"] = None

    return jsonify(state)


@app.route("/control/<action>")
def control(action):
    """Start/stop the camera feed."""
    with state_lock:
        if action == "start":
            current_state["active"] = True
        elif action == "stop":
            current_state["active"] = False

    return jsonify({"status": "ok", "active": current_state["active"]})


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  🐵 Hand Gesture Recognition - Monkey Match")
    print("  Open http://localhost:5000 in your browser")
    print("=" * 60 + "\n")
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
