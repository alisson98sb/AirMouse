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

def is_hand_closed(lmList):
    """Detecta se a mão está fechada verificando se os dedos estão dobrados"""
    # Verifica quantos dedos estão levantados
    fingers_up = 0

    # Polegar (compara X ao invés de Y devido à orientação)
    if lmList[4][0] > lmList[3][0]:  # Polegar para direita = aberto
        fingers_up += 1

    # Outros dedos (indicador, médio, anelar, mínimo)
    finger_tips = [8, 12, 16, 20]  # Pontas dos dedos
    finger_pips = [6, 10, 14, 18]  # Articulações PIP

    for tip, pip in zip(finger_tips, finger_pips):
        # Se a ponta está acima da articulação = dedo levantado
        if lmList[tip][1] < lmList[pip][1]:
            fingers_up += 1

    # Mão fechada = 0 ou 1 dedo levantado
    return fingers_up <= 1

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

            # Usa o indicador para movimentar o cursor
            x1, y1 = lmList[8]  # Indicador

            # Movimento do mouse - mapeamento MUITO ampliado para alta sensibilidade
            # Usa uma área bem menor da câmera mapeada para toda a tela
            frame_margin_x = w * 0.30  # 30% de margem em cada lado (maior sensibilidade)
            frame_margin_y = h * 0.25  # 25% de margem superior/inferior (maior sensibilidade)

            mouse_x = np.interp(x1, (frame_margin_x, w - frame_margin_x), (0, wScr))
            mouse_y = np.interp(y1, (frame_margin_y, h - frame_margin_y), (0, hScr))

            # Limita para não sair da tela
            mouse_x = max(0, min(wScr - 1, mouse_x))
            mouse_y = max(0, min(hScr - 1, mouse_y))

            pyautogui.moveTo(mouse_x, mouse_y)

            # Clique com debouncing (quando a mão está fechada)
            hand_closed = is_hand_closed(lmList)

            if hand_closed and not clicking:
                pyautogui.click()
                clicking = True
            elif not hand_closed:
                clicking = False

            # Feedback visual do estado de clique
            color = (0, 255, 0) if clicking else (255, 0, 0)

            # Desenha círculo no indicador
            cv2.circle(img, (x1, y1), 15, color, cv2.FILLED)

            # Mostra estado no vídeo
            status_text = f"{'MAO FECHADA - CLICANDO' if clicking else 'MAO ABERTA - Movendo'}"
            cv2.putText(img, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

    cv2.imshow("Hand Mouse", img)
    cv2.waitKey(1)
