import cv2
import mediapipe as mp
import pyautogui
import numpy as np

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

wScr, hScr = pyautogui.size()

cap = cv2.VideoCapture(0)

# Estado para debouncing do clique
clicking = False

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)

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

            # Movimento do mouse - mapeamento ampliado para facilitar alcançar toda a tela
            # Usa uma área menor da câmera (com margens) mapeada para toda a tela
            frame_margin_x = w * 0.15  # 15% de margem em cada lado
            frame_margin_y = h * 0.10  # 10% de margem superior/inferior

            mouse_x = np.interp(x1, (frame_margin_x, w - frame_margin_x), (0, wScr))
            mouse_y = np.interp(y1, (frame_margin_y, h - frame_margin_y), (0, hScr))

            # Limita para não sair da tela
            mouse_x = max(0, min(wScr - 1, mouse_x))
            mouse_y = max(0, min(hScr - 1, mouse_y))

            pyautogui.moveTo(mouse_x, mouse_y)

            # Clique com debouncing (quando indicador e polegar se aproximam)
            dist = np.hypot(x2 - x1, y2 - y1)

            # Thresholds para histerese (evita múltiplos cliques)
            click_threshold = 25  # Distância para iniciar clique (menor = mais difícil)
            release_threshold = 40  # Distância para liberar clique

            if dist < click_threshold and not clicking:
                pyautogui.click()
                clicking = True
            elif dist > release_threshold:
                clicking = False

            # Feedback visual do estado de clique
            color = (0, 255, 0) if clicking else (255, 0, 0)
            cv2.circle(img, (x1, y1), 10, color, cv2.FILLED)
            cv2.circle(img, (x2, y2), 10, color, cv2.FILLED)
            cv2.line(img, (x1, y1), (x2, y2), color, 3)

            # Mostra distância e estado no vídeo
            status_text = f"Dist: {int(dist)} | {'CLICANDO' if clicking else 'Livre'}"
            cv2.putText(img, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

    cv2.imshow("Hand Mouse", img)
    cv2.waitKey(1)
