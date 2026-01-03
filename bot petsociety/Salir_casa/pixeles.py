import cv2
import numpy as np
import pyautogui
import time

# --- CONFIGURACIÓN ---
# --- CONFIGURACIÓN DE PRUEBA ---

# 1. El área de la pantalla donde ocurre la pesca.
ZONA_DE_PESCA = (340, 275, 1214, 468) 

# 2. Rango de color de prueba: buscará CUALQUIER COSA que sea muy brillante.
limite_inferior = np.array([0, 0, 250])
limite_superior = np.array([130, 255, 255])
# ---------------------------------

# --------------------

print("Iniciando monitor de píxeles...")
print("Presiona la tecla 'q' en la ventana de la máscara para salir.")

try:
    while True:
        # Captura un screenshot del área de pesca
        screenshot = pyautogui.screenshot(region=ZONA_DE_PESCA)
        img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

        # Aplica la máscara de color para aislar la salpicadura
        hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
        mascara = cv2.inRange(hsv, limite_inferior, limite_superior)

        # Cuenta la cantidad de píxeles blancos (el color de la salpicadura)
        cantidad_pixeles = cv2.countNonZero(mascara)

        # Muestra la cantidad en la consola
        print(f"Píxeles de splash detectados: {cantidad_pixeles}   ", end='\r')

        # Muestra una ventana con la máscara en tiempo real
        cv2.imshow("Monitor en Tiempo Real (Máscara)", mascara)

        # Sale del bucle si se presiona la tecla 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("\nMonitor detenido.")
finally:
    # Cierra todas las ventanas de OpenCV
    cv2.destroyAllWindows()
    print("Programa finalizado.")