# 🎵 Hand Gesture Volume Control

This project allows you to **control your system volume** using **hand gestures** with the help of **OpenCV**, **MediaPipe**, and **Pycaw**.  
By moving your **thumb** and **index finger**, you can increase or decrease the system volume in real-time.

---

## 📌 Features
- Real-time hand tracking using **MediaPipe Hands**.
- Gesture-based control:
  - **Pinch fingers close** → Lower Volume  
  - **Spread fingers apart** → Increase Volume  
- Visual feedback:
  - Volume percentage on screen.
  - Volume bar indicator.
  - FPS (frames per second) display.

---

## 🛠️ Requirements
Make sure you have Python 3.8+ installed.

Install dependencies:
```bash
pip install opencv-python mediapipe numpy pycaw comtypes
