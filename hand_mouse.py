import cv2
import mediapipe as mp
import pyautogui
import numpy as np

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

wScr, hScr = pyautogui.size()

cap = cv2.VideoCapture(0)

while True:
    success, img = cap.read()
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            lmList = []

            for id, lm in enumerate(handLms.landmark):
                h, w, c = img.shape
                lmList.append((int(lm.x * w), int(lm.y * h)))

            x1, y1 = lmList[8]  # Indicador
            x2, y2 = lmList[4]  # Polegar

            # Movimento do mouse
            mouse_x = np.interp(x1, (0, w), (0, wScr))
            mouse_y = np.interp(y1, (0, h), (0, hScr))
            pyautogui.moveTo(mouse_x, mouse_y)

            # Clique (quando indicador e polegar se aproximam)
            dist = np.hypot(x2 - x1, y2 - y1)
            if dist < 35:
                pyautogui.click()

            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

    cv2.imshow("Hand Mouse", img)
    cv2.waitKey(1)
