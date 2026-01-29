import cv2
import mediapipe as mp
import time
import math
import pyautogui
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import os, warnings, absl.logging

# Hide TensorFlow / Mediapipe warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
warnings.filterwarnings("ignore")
absl.logging.set_verbosity(absl.logging.ERROR)

# Volume controller init
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume_controller = cast(interface, POINTER(IAudioEndpointVolume))

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1,
                       min_detection_confidence=0.7,
                       min_tracking_confidence=0.7)

cap = cv2.VideoCapture(0)
prev_time = 0
TIP_IDS = [4, 8, 12, 16, 20]

def fingers_up(lm_list):
    if not lm_list: return [False]*5
    fingers = []
    # Thumb
    fingers.append(lm_list[4][0] < lm_list[3][0])
    # Other fingers
    for id in range(1,5):
        fingers.append(lm_list[TIP_IDS[id]][1] < lm_list[TIP_IDS[id]-2][1])
    return fingers

def distance(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])

# Actions
def play_pause(): pyautogui.press('space')
def volume_up():
    cur = volume_controller.GetMasterVolumeLevelScalar()
    new = min(1.0, cur+0.05)
    volume_controller.SetMasterVolumeLevelScalar(new, None)
    return int(new*100)
def volume_down():
    cur = volume_controller.GetMasterVolumeLevelScalar()
    new = max(0.0, cur-0.05)
    volume_controller.SetMasterVolumeLevelScalar(new, None)
    return int(new*100)
def left_click(): pyautogui.click()
def right_click(): pyautogui.click(button='right')
def scroll_up(): pyautogui.scroll(300)
def scroll_down(): pyautogui.scroll(-300)

# New shortcuts
def select_all(): pyautogui.hotkey("ctrl", "a")
def copy_cmd():   pyautogui.hotkey("ctrl", "c")
def paste_cmd():  pyautogui.hotkey("ctrl", "v")

last_action_time = 0
COOLDOWN = 0.6
status_text = ""

print("✅ Gesture Control (Select/Copy/Paste) started. Press 'q' to quit.")

while True:
    success, img = cap.read()
    if not success: break
    img = cv2.flip(img, 1)
    results = hands.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))

    lm_list = []
    if results.multi_hand_landmarks:
        h, w, _ = img.shape
        for lm in results.multi_hand_landmarks[0].landmark:
            lm_list.append((int(lm.x * w), int(lm.y * h)))
        mp_draw.draw_landmarks(img, results.multi_hand_landmarks[0], mp_hands.HAND_CONNECTIONS)

        up = fingers_up(lm_list)
        fingers_count = sum(up)
        now = time.time()

        if now - last_action_time > COOLDOWN:
            # === Special Single-Finger Shortcuts ===
            if up == [True, False, False, False, False]:
                copy_cmd(); status_text = "📋 Copy (Ctrl+C)"
                last_action_time = now
            elif up == [False, True, False, False, False]:
                select_all(); status_text = "🖱️ Select All (Ctrl+A)"
                last_action_time = now
            elif up == [False, False, True, False, False]:
                paste_cmd(); status_text = "📋 Paste (Ctrl+V)"
                last_action_time = now

            # === Volume Control (Thumb gesture) ===
            elif up[0] and not any(up[1:]):  # only thumb
                if lm_list[4][1] < lm_list[0][1]:
                    vol = volume_up(); status_text = f"🔊 Volume Up: {vol}%"
                else:
                    vol = volume_down(); status_text = f"🔉 Volume Down: {vol}%"
                last_action_time = now

            # === Normal Controls ===
            elif fingers_count == 0:
                left_click(); status_text = "🖱️ Left Click"
                last_action_time = now
            elif fingers_count == 1 and up[1]:
                # Cursor control with index
                screen_w, screen_h = pyautogui.size()
                ix, iy = lm_list[8]
                pyautogui.moveTo(int(ix/w*screen_w), int(iy/h*screen_h), duration=0.05)
                if distance(lm_list[8], lm_list[4]) < 40:
                    left_click(); status_text = "🖱️ Pinch -> Left Click"
                    last_action_time = now
            elif fingers_count == 2 and up[1] and up[2]:
                right_click(); status_text = "🖱️ Right Click"
                last_action_time = now
            elif fingers_count == 3:
                scroll_down(); status_text = "📜 Scroll Down"
                last_action_time = now
            elif fingers_count == 4:
                scroll_up(); status_text = "📜 Scroll Up"
                last_action_time = now
            elif fingers_count == 5:
                play_pause(); status_text = "⏯️ Play/Pause"
                last_action_time = now

    # FPS
    curr_time = time.time()
    fps = 1 / (curr_time - prev_time) if prev_time else 0
    prev_time = curr_time
    cv2.putText(img, f'FPS:{int(fps)}', (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

    # Show current status on screen
    if status_text:
        cv2.putText(img, status_text, (10, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 3)

    cv2.imshow("Gesture Control (Windows)", img)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()
