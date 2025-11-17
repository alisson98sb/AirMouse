import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

wScr, hScr = pyautogui.size()

cap = cv2.VideoCapture(0)

# Estado para controle do clique com temporizador
fist_start_time = None  # Momento em que começou a fechar a mão
click_executed = False  # Se o clique já foi executado neste ciclo
CLICK_HOLD_TIME = 3.0  # Tempo necessário (em segundos) para executar o clique

# Variáveis para suavização do movimento (smoothing)
smooth_x = None  # Posição X suavizada
smooth_y = None  # Posição Y suavizada
SMOOTHING_OPEN = 0.5  # Fator de suavização quando mão está aberta (0-1, maior = mais responsivo)
SMOOTHING_CLOSED = 0.08  # Fator de suavização quando mão está fechada (menor = mais suave)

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

            # Detecta se a mão está fechada ANTES de mover o cursor
            hand_closed = is_hand_closed(lmList)

            # Aplica suavização (EMA - Exponential Moving Average)
            # Escolhe fator de suavização baseado no estado da mão
            alpha = SMOOTHING_CLOSED if hand_closed else SMOOTHING_OPEN

            # Inicializa smooth_x e smooth_y se for a primeira vez
            if smooth_x is None or smooth_y is None:
                smooth_x = mouse_x
                smooth_y = mouse_y
            else:
                # EMA: novo_valor = alpha * valor_atual + (1 - alpha) * valor_anterior
                smooth_x = alpha * mouse_x + (1 - alpha) * smooth_x
                smooth_y = alpha * mouse_y + (1 - alpha) * smooth_y

            # Move o cursor usando a posição suavizada
            pyautogui.moveTo(int(smooth_x), int(smooth_y))

            if hand_closed:
                # Mão fechada detectada
                if fist_start_time is None:
                    # Primeira vez que detecta mão fechada
                    fist_start_time = time.time()
                    click_executed = False

                # Calcula quanto tempo a mão está fechada
                elapsed_time = time.time() - fist_start_time

                # Verifica se completou 3 segundos
                if elapsed_time >= CLICK_HOLD_TIME and not click_executed:
                    pyautogui.click()
                    click_executed = True

                # Feedback visual - progresso do temporizador
                progress = min(elapsed_time / CLICK_HOLD_TIME, 1.0)

                # Cor do indicador baseada no progresso
                if click_executed:
                    color = (0, 255, 0)  # Verde - clique executado
                else:
                    # Gradiente de amarelo para verde
                    color = (0, int(255 * progress), 255)

                # Desenha círculo no indicador
                cv2.circle(img, (x1, y1), 15, color, cv2.FILLED)

                # Desenha barra de progresso
                bar_width = 200
                bar_height = 30
                bar_x = 10
                bar_y = 50

                # Fundo da barra
                cv2.rectangle(img, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (50, 50, 50), -1)

                # Progresso
                progress_width = int(bar_width * progress)
                cv2.rectangle(img, (bar_x, bar_y), (bar_x + progress_width, bar_y + bar_height), color, -1)

                # Borda da barra
                cv2.rectangle(img, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (255, 255, 255), 2)

                # Texto do temporizador
                timer_text = f"{elapsed_time:.1f}s / {CLICK_HOLD_TIME:.1f}s"
                cv2.putText(img, timer_text, (bar_x + 50, bar_y + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

                # Status
                if click_executed:
                    status_text = "CLIQUE EXECUTADO!"
                else:
                    status_text = f"Mantenha a mao fechada..."
                cv2.putText(img, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            else:
                # Mão aberta - reseta o temporizador
                fist_start_time = None
                click_executed = False

                # Feedback visual normal
                color = (255, 0, 0)  # Vermelho - modo de movimento
                cv2.circle(img, (x1, y1), 15, color, cv2.FILLED)
                cv2.putText(img, "Movendo cursor", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

    cv2.imshow("Hand Mouse", img)
    cv2.waitKey(1)
