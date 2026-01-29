import cv2
import mediapipe as mp
import time
import pyautogui
import screen_brightness_control as sbc
import os

# 🖐️ Initialize Mediapipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# ⏱️ Gesture delay
gesture_delay = 1.0  # seconds
last_action_time = 0

# 🎥 Start Webcam
cap = cv2.VideoCapture(0)

print("🤖 Advanced Gesture Control Started...")
print("""
👉 Commands:
✋ All Fingers Up → Play/Pause
👆 Index Up → Scroll Up
👇 Index Down → Scroll Down
👍 Thumb Up → Volume Up
👎 Thumb Down → Volume Down
✌️ Two Fingers Up → Brightness Up
🤞 Two Fingers Down → Brightness Down
👊 All Down → Lock Screen
🖖 Thumb + Little → Shutdown
🤙 Thumb + Index → Select All
👌 Thumb + Middle → Copy
🤌 Thumb + Ring → Paste
🫰 Thumb + Pinky Down + Index Up → Screenshot 📸
""")

while True:
    success, img = cap.read()
    if not success:
        break

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            lm_list = []
            for id, lm in enumerate(hand_landmarks.landmark):
                h, w, c = img.shape
                lm_list.append((int(lm.x * w), int(lm.y * h)))

            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            if lm_list:
                tips = [4, 8, 12, 16, 20]
                fingers = []

                # Thumb
                if lm_list[tips[0]][0] > lm_list[tips[0] - 1][0]:
                    fingers.append(True)
                else:
                    fingers.append(False)

                # Other four fingers
                for i in range(1, 5):
                    if lm_list[tips[i]][1] < lm_list[tips[i] - 2][1]:
                        fingers.append(True)
                    else:
                        fingers.append(False)

                current_time = time.time()

                if current_time - last_action_time > gesture_delay:

                    # ▶️ Play/Pause
                    if fingers == [True, True, True, True, True]:
                        print("▶️ Play/Pause")
                        pyautogui.press("playpause")

                    # ⬆️ Scroll Up
                    elif fingers == [False, True, True, True, True]:
                        print("⬆️ Scroll Up")
                        pyautogui.scroll(800)

                    # ⬇️ Scroll Down
                    elif fingers == [False, False, True, True, True]:
                        print("⬇️ Scroll Down")
                        pyautogui.scroll(-800)

                    # 🔊 Volume Up
                    elif fingers == [False, False, False, False, True]:
                        print("🔊 Volume Up")
                        pyautogui.press("volumeup")

                    # 🔉 Volume Down
                    elif fingers == [True, False, False, False, False]:
                        print("🔉 Volume Down")
                        pyautogui.press("volumedown")

                    # ☀️ Brightness Up
                    elif fingers == [False, True, True, False, False]:
                        print("☀️ Brightness Up")
                        try:
                            current = sbc.get_brightness(display=0)[0]
                            sbc.set_brightness(min(current + 10, 100))
                        except Exception as e:
                            print("Brightness error:", e)

                    # 🌙 Brightness Down
                    elif fingers == [False, False, False, True, True]:
                        print("🌙 Brightness Down")
                        try:
                            current = sbc.get_brightness(display=0)[0]
                            sbc.set_brightness(max(current - 10, 0))
                        except Exception as e:
                            print("Brightness error:", e)

                    # 🔒 Lock Screen
                    elif fingers == [False, False, False, False, False]:
                        print("🔒 Lock Screen")
                        os.system("rundll32.exe user32.dll,LockWorkStation")

                    # 💻 Shutdown
                    elif fingers == [True, False, False, False, True]:
                        print("💻 Shutdown...")
                        os.system("shutdown /s /t 1")

                    # 🖱️ Select All
                    elif fingers == [True, True, False, False, False]:
                        print("🖱️ Select All (Ctrl+A)")
                        pyautogui.hotkey("ctrl", "a")

                    # 📋 Copy
                    elif fingers == [True, False, True, False, False]:
                        print("📋 Copy (Ctrl+C)")
                        pyautogui.hotkey("ctrl", "c")

                    # 📄 Paste
                    elif fingers == [True, False, False, True, False]:
                        print("📄 Paste (Ctrl+V)")
                        pyautogui.hotkey("ctrl", "v")

                    # 📸 Screenshot (Thumb + Index Up + Others Down)
                    elif fingers == [True, True, False, False, False]:
                        print("📸 Screenshot Taken!")
                        screenshot = pyautogui.screenshot()
                        file_name = f"screenshot_{int(time.time())}.png"
                        screenshot.save(file_name)
                        print(f"Saved: {file_name}")

                    last_action_time = current_time

    cv2.imshow("Gesture Control", img)
    if cv2.waitKey(1) & 0xFF == 27:  # ESC to exit
        break

cap.release()
cv2.destroyAllWindows()
