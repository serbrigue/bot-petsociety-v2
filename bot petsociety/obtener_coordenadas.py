import pyautogui
import time

print("Mueve el mouse para ver las coordenadas. Presiona Ctrl+C para salir.")

try:
    while True:
        # Obtiene y muestra la posición actual del mouse
        x, y = pyautogui.position()
        posicion_str = f"X: {str(x).rjust(4)} Y: {str(y).rjust(4)}"
        print(posicion_str, end='\r') # \r vuelve al inicio de la línea
        time.sleep(0.1)
except KeyboardInterrupt:
    print("\n¡Coordenadas listas!")