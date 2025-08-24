import cv2
import time
import numpy as np
import mediapipe as mp
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# ------------------- Constants -------------------
GREEN = (0, 255, 0)
PURPLE = (255, 0, 255)
BLUE = (255, 0, 0)
VOL_BAR_START = 400
VOL_BAR_END = 150
HAND_RANGE = [50, 300]

# ------------------- Hand Detection Class -------------------
class HandDetector:
    def __init__(self, mode=False, maxHands=2, detectionCon=0.7, trackCon=0.7):
        self.mode = mode
        self.maxHands = maxHands
        self.detectionCon = detectionCon
        self.trackCon = trackCon

        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.maxHands,
            min_detection_confidence=self.detectionCon,
            min_tracking_confidence=self.trackCon,
        )
        self.mpDraw = mp.solutions.drawing_utils
        self.results = None

    def findHands(self, img, draw=True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(imgRGB)

        if self.results.multi_hand_landmarks:
            for handLms in self.results.multi_hand_landmarks:
                if draw:
                    self.mpDraw.draw_landmarks(
                        img, handLms, self.mpHands.HAND_CONNECTIONS
                    )
        return img

    def findPosition(self, img, handNo=0, draw=True):
        lmList = []
        if self.results.multi_hand_landmarks:
            myHand = self.results.multi_hand_landmarks[handNo]
            h, w, _ = img.shape
            for id, lm in enumerate(myHand.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lmList.append([id, cx, cy])
                if draw:
                    cv2.circle(img, (cx, cy), 7, BLUE, cv2.FILLED)
        return lmList


# ------------------- Audio Control Setup -------------------
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))

volRange = volume.GetVolumeRange()
minVol, maxVol = volRange[0], volRange[1]

# ------------------- Main Program -------------------
cap = cv2.VideoCapture(0)
detector = HandDetector(detectionCon=0.8, trackCon=0.8)

volBar = VOL_BAR_START
volPer = 0
pTime = 0

while True:
    success, img = cap.read()
    if not success:
        break

    img = detector.findHands(img)
    lmList = detector.findPosition(img, draw=False)

    if lmList:
        # Thumb tip = 4, Index finger tip = 8
        x1, y1 = lmList[4][1], lmList[4][2]
        x2, y2 = lmList[8][1], lmList[8][2]
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

        cv2.circle(img, (x1, y1), 7, PURPLE, cv2.FILLED)
        cv2.circle(img, (x2, y2), 7, PURPLE, cv2.FILLED)
        cv2.line(img, (x1, y1), (x2, y2), PURPLE, 3)
        cv2.circle(img, (cx, cy), 7, GREEN, cv2.FILLED)

        length = np.hypot(x2 - x1, y2 - y1)

        # Map hand distance to volume
        vol = np.interp(length, HAND_RANGE, [minVol, maxVol])
        volBar = np.interp(length, HAND_RANGE, [VOL_BAR_START, VOL_BAR_END])
        volPer = np.interp(length, HAND_RANGE, [0, 100])
        volume.SetMasterVolumeLevel(vol, None)

        if length < HAND_RANGE[0]:
            cv2.circle(img, (cx, cy), 7, GREEN, cv2.FILLED)

    # Draw volume bar
    cv2.rectangle(img, (50, VOL_BAR_END), (85, VOL_BAR_START), GREEN, 3)
    cv2.rectangle(img, (50, int(volBar)), (85, VOL_BAR_START), GREEN, cv2.FILLED)
    cv2.putText(
        img, f"{int(volPer)} %", (40, 450), cv2.FONT_HERSHEY_COMPLEX, 1, GREEN, 3
    )

    # FPS
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime  # update previous time
    cv2.putText(img, f"FPS: {int(fps)}", (40, 50), cv2.FONT_HERSHEY_COMPLEX, 1, BLUE, 3)

    cv2.imshow("Img", img)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
