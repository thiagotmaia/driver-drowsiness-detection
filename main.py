"""Aplicação de borda: detecção de sonolência em tempo real no notebook.

Entrada: frames da webcam (cv2.VideoCapture(0)).
Fluxo por frame: detector.EyeDetector (YOLOv8n) -> tempo contínuo de olhos fechados ->
events.compute_fatigue_state (estados 0 a 3) -> alerta sonoro local (alert.py) e
envio do estado ao ESP32 pela serial (hardware.py) -> eventos de fadiga e bocejo
para a fila SQLite e a API (events.EventSender).
Saída: janela com a imagem e o painel de estado; eventos enviados a config.API_URL.
Configuração em config.py. Executar com: python main.py (Esc encerra; a tecla z alterna a tela cheia).
"""
import cv2
import time
from detector import EyeDetector
from alert import AlertSystem
from hardware import AlertHardware
from events import DurationTracker, EpisodeTracker, EventSender, compute_fatigue_state
from datetime import datetime, timezone
import numpy as np
import config


detector = EyeDetector()
alert = AlertSystem()
hardware = AlertHardware()
sender = EventSender()
tracker = EpisodeTracker()
yawn_tracker = DurationTracker(config.YAWN_MIN_TIME)
fps, last_frame = 0.0, time.time()

cap = cv2.VideoCapture(0)

closed_start = None
fullscreen = False 

WINDOW = "Detector de Face"
cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)


def draw_ui(frame, is_closed, timer):
    h, w, _ = frame.shape
    MAX_TIME = config.ALERT_TIME

    if is_closed and timer >= MAX_TIME:
        # Borda Vermelha (Alerta Crítico)
        cv2.rectangle(frame, (0,0), (w,h), (0,0,255), 15)
        cv2.putText(frame, "ALERTA: Olhos fechados!", (50, 80),
                     cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,0,255), 3)
    else:
        # Borda Normal (Ciano Escuro/Azul)
        cv2.rectangle(frame, (0,0), (w,h), (0,40, 200,), 2)

    cv2.rectangle(frame, (0,0), (w,50), (20,20,20), -1)

    cv2.putText(frame, "Detector de Face", (20, 35),
                 cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,255,255), 2)

    now = datetime.now().strftime("%H:%M:%S")
    cv2.putText(frame, now, (w-150, 35),
                 cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
    
    # STATUS TEXTUAL
    status_text = "Status: Olhos Abertos"
    status_color = (0, 255, 0) # Verde
    
    if is_closed:
        status_text = "Status: Olhos Fechados"
        status_color = (0, 165, 255) # Laranja
        if timer >= MAX_TIME:
            status_text = "Status: SONOLENCIA !"
            status_color = (0, 0, 255) # Vermelho
            
    cv2.putText(frame, status_text, (50, h - 30),
                 cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)


    # BARRA DE PROGRESSO
    if is_closed:
        progress = min(timer / MAX_TIME, 1.0) 
        
        # Posições e Dimensões da Barra (canto inferior direito)
        bar_w = 100
        bar_h = 15
        bar_x = w - bar_w - 50
        bar_y = h - bar_h - 30
        
        # Fundo da barra (Cinza Escuro)
        cv2.rectangle(frame, (bar_x, bar_y), 
                      (bar_x + bar_w, bar_y + bar_h), (50, 50, 50), -1)
        
        # Preenchimento da barra
        fill_color = (0, 255, 255) # Amarelo/Ciano
        if progress >= 1.0:
            fill_color = (0, 0, 255) # Vermelho
            
        cv2.rectangle(frame, (bar_x, bar_y), 
                      (bar_x + int(bar_w * progress), bar_y + bar_h), 
                      fill_color, -1)
                      
        # Borda da barra (Branca)
        cv2.rectangle(frame, (bar_x, bar_y), 
                      (bar_x + bar_w, bar_y + bar_h), (255, 255, 255), 1)

    return frame


while True:
    ret, frame = cap.read()
    t_frame = time.perf_counter()  # início da medição da latência do alerta (Tabela 3)
    if not ret:
        break
    
    

    is_closed = detector.detect(frame)

    # CONTAGEM
    timer = 0
    if is_closed:
        if closed_start is None:
            closed_start = time.time()
        timer = time.time() - closed_start
    else:
        closed_start = None
        alert.stop()

    # ALERTA SONORO E PAINEL FÍSICO (ESP32)
    if timer >= config.ALERT_TIME:
        alert.play()

    state = compute_fatigue_state(is_closed, timer)
    hardware.poll_gps()  # posição do NEO-6M, se ligado ao ESP32 (antes do send_state, que pode limpar o buffer)
    # Atraso de amostragem: quanto o tempo de olhos fechados já passou do limiar quando o frame percebeu a troca.
    limiar = {"1": config.BLINK_IGNORE_TIME, "2": config.ATTENTION_TIME, "3": config.ALERT_TIME}.get(state)
    hardware.send_state(state, t_frame, {"ms_apos_limiar": round((timer - limiar) * 1000, 1) if limiar else None,
                                         "ms_inferencia": round(detector.inference_ms, 1)})

    now = time.time()
    fps = 0.9 * fps + 0.1 / max(now - last_frame, 1e-3) if fps else 1 / max(now - last_frame, 1e-3)
    last_frame = now
    telemetria = {"fps_operacional": round(fps, 1), "latencia_inferencia_ms": round(detector.inference_ms, 1)}
    for tipo, ev in (("FADIGA_OLHOS_FECHADOS", tracker.update(is_closed, state, now, detector.closed_conf)),
                     ("FADIGA_BOCEJO", yawn_tracker.update(detector.yawning, now, detector.yawn_conf))):
        if ev:
            sender.send({
                "id_dispositivo": config.DEVICE_ID,
                "timestamp": datetime.fromtimestamp(ev["inicio"], timezone.utc).isoformat(),
                "evento_tipo": tipo,
                "nivel_fadiga": ev["nivel"],
                "duracao_ms": ev["duracao_ms"],
                "confiabilidade_modelo": round(ev["confianca"], 2),
                "alerta_emitido": ev["alerta"],
                "alerta_duracao_ms": max(ev["duracao_ms"] - config.ALERT_TIME * 1000, 0) if ev["alerta"] else None,
                "telemetria": telemetria,
                "localizacao": hardware.localizacao(),  # None sem GPS ou sem fix
            })

    # DESENHO INTERFACE (CHAMADA SEM EAR)
    frame = draw_ui(frame, is_closed, timer)

    # Exibe o frame na janela
    cv2.imshow(WINDOW, frame)

    # Captura a tecla pressionada
    k = cv2.waitKey(1)

    # === F11 TELA CHEIA (CORRIGIDO) ===
    if k == 122: # F11
        fullscreen = not fullscreen
        if fullscreen:
            # Alterna para MODO TELA CHEIA
            cv2.setWindowProperty(WINDOW,
                cv2.WND_PROP_FULLSCREEN,
                cv2.WINDOW_FULLSCREEN)
        else:
            # Alterna para MODO JANELA
            cv2.setWindowProperty(WINDOW,
                cv2.WND_PROP_FULLSCREEN,
                cv2.WINDOW_NORMAL)
    # ==================================

    # ESC = SAIR
    if k == 27:
        break

# Limpeza e Encerramento
cap.release()
cv2.destroyAllWindows()
alert.stop()
hardware.close()