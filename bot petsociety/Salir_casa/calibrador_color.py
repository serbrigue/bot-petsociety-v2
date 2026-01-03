import cv2
import numpy as np

def nada(x):
    """Función vacía requerida por los trackbars de OpenCV."""
    pass

# Carga la imagen del charco que subiste
# ¡Asegúrate de que el nombre del archivo sea correcto!
imagen = cv2.imread('Charco.png')
if imagen is None:
    print("Error: No se pudo cargar la imagen. Revisa que el nombre del archivo esté bien escrito y en la misma carpeta.")
    exit()

# Convierte la imagen a formato HSV
hsv = cv2.cvtColor(imagen, cv2.COLOR_BGR2HSV)

# Crea una ventana para los controles
cv2.namedWindow('Calibrador HSV')

# Crea los controles deslizantes (trackbars) para los valores HSV
# H (Tono): 0-179
# S (Saturación): 0-255
# V (Valor/Brillo): 0-255
cv2.createTrackbar('H Min', 'Calibrador HSV', 90, 179, nada)
cv2.createTrackbar('S Min', 'Calibrador HSV', 80, 255, nada)
cv2.createTrackbar('V Min', 'Calibrador HSV', 100, 255, nada)
cv2.createTrackbar('H Max', 'Calibrador HSV', 130, 179, nada)
cv2.createTrackbar('S Max', 'Calibrador HSV', 255, 255, nada)
cv2.createTrackbar('V Max', 'Calibrador HSV', 255, 255, nada)

print("Mueve los deslizadores hasta que el charco se vea blanco en la ventana 'Máscara'.")
print("Presiona la tecla 'q' para salir.")

while True:
    # Lee los valores actuales de los controles deslizantes
    h_min = cv2.getTrackbarPos('H Min', 'Calibrador HSV')
    s_min = cv2.getTrackbarPos('S Min', 'Calibrador HSV')
    v_min = cv2.getTrackbarPos('V Min', 'Calibrador HSV')
    h_max = cv2.getTrackbarPos('H Max', 'Calibrador HSV')
    s_max = cv2.getTrackbarPos('S Max', 'Calibrador HSV')
    v_max = cv2.getTrackbarPos('V Max', 'Calibrador HSV')

    # Crea los arrays de numpy con los límites inferior y superior
    limite_inferior = np.array([h_min, s_min, v_min])
    limite_superior = np.array([h_max, s_max, v_max])

    # Crea la máscara usando los límites
    mascara = cv2.inRange(hsv, limite_inferior, limite_superior)

    # Muestra la máscara resultante y la imagen original
    cv2.imshow('Imagen Original', imagen)
    cv2.imshow('Máscara', mascara)

    # Termina el bucle si se presiona la tecla 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cierra todas las ventanas al salir
cv2.destroyAllWindows()

# Imprime los valores finales para que los copies
print("\n--- ¡Valores listos para tu bot! ---")
print(f"limite_inferior = np.array([{h_min}, {s_min}, {v_min}])")
print(f"limite_superior = np.array([{h_max}, {s_max}, {v_max}])")