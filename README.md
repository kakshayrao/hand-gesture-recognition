# Hand Gesture Recognition

A real-time hand gesture recognition web app that detects your hand gestures via webcam and shows the matching monkey reaction side-by-side. Built with **Python**, **Flask**, **OpenCV**, and **MediaPipe**.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0+-green?logo=flask&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10.30+-orange?logo=google&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-red?logo=opencv&logoColor=white)

---

## ✨ Features

- **Real-time gesture detection** — Detects hand gestures from your webcam at 30+ FPS
- **Side-by-side display** — Your camera feed on the left, matching monkey image on the right
- **8 supported gestures** — Peace ✌️, Thumbs Up 👍, Open Palm 🖐️, Point Up ☝️, Hang Loose 🤙, Fist ✊, Monkey Pose 🐵, Hands Up 🎉
- **Beautiful dark UI** — Glassmorphism design with smooth animations
- **Camera controls** — Start, Stop, and Close buttons
- **Hand landmark visualization** — See the hand skeleton drawn on your camera feed


## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/kakshayrao/monkey-gesture.git
cd monkey-gesture
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Download MediaPipe models

```bash
python download_models.py
```

This downloads ~13 MB of model files into the `models/` folder.

### 4. Run the app

```bash
python app.py
```

### 5. Open in browser

Go to **http://localhost:5000** and start making gestures! 🐵

## 📁 Project Structure

```
monkey-gesture/
├── app.py                  # Flask web server + video streaming
├── gesture_detector.py     # MediaPipe hand & pose detection engine
├── download_models.py      # Script to download ML models
├── requirements.txt        # Python dependencies
├── .gitignore
├── README.md
├── models/                 # MediaPipe model files (gitignored)
│   ├── hand_landmarker.task
│   └── pose_landmarker.task
├── static/
│   ├── assets/             # Monkey reaction images
│   │   ├── monkey_laughing.png
│   │   ├── monkey_peace.png
│   │   ├── monkey_pointing.png
│   │   ├── monkey_thinking.png
│   │   └── monkey_thumbsup.png
│   ├── css/
│   │   └── style.css       # Dark glassmorphism theme
│   └── js/
│       └── app.js          # Frontend gesture display logic
└── templates/
    └── index.html          # Main web page
```

## 🛠️ Tech Stack

- **Backend**: Python 3.10+, Flask
- **Computer Vision**: OpenCV, MediaPipe Tasks API
- **Frontend**: HTML5, CSS3 (glassmorphism), Vanilla JavaScript
- **ML Models**: MediaPipe HandLandmarker + PoseLandmarker
- **Streaming**: MJPEG over HTTP

## 🎨 Customization

### Adding your own monkey images

Replace the images in `static/assets/` with your own. The filename mapping is configured in `app.py`:

```python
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
```

### Adjusting detection sensitivity

In `app.py`, change the confidence thresholds:

```python
detector = GestureDetector(
    min_detection_confidence=0.7,   # Lower = more sensitive
    min_tracking_confidence=0.6,    # Lower = smoother tracking
)
```

## 📄 License

MIT License — feel free to use, modify, and distribute.
