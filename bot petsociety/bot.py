import pyautogui
import cv2
import numpy as np
import time
import os

# --- 1. FUNCIONES DE ACCIÓN (Nivel Bajo) ---

def encontrar_y_clicar(imagen_plantilla, confianza=0.8, realizar_clic=True, region=None):
    """
    Busca una imagen y opcionalmente hace clic en ella.
    Devuelve las coordenadas si la encuentra, si no, devuelve None.
    """
    try:
        template = cv2.imread(imagen_plantilla)
        # MEJORA: Verifica si la imagen se cargó correctamente.
        if template is None:
            print(f"Error: No se pudo cargar la imagen '{imagen_plantilla}'. Revisa la ruta.")
            return None
        
        h, w, _ = template.shape
        screenshot = pyautogui.screenshot(region=region)
        screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        resultado = cv2.matchTemplate(screenshot_cv, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(resultado)

        if max_val > confianza:
            # Ajusta las coordenadas si se usó una región
            if region:
                x_global = max_loc[0] + w // 2 + region[0]
                y_global = max_loc[1] + h // 2 + region[1]
            else:
                x_global = max_loc[0] + w // 2
                y_global = max_loc[1] + h // 2
            
            if realizar_clic:
                pyautogui.click((x_global, y_global))

            return (x_global, y_global)
        else:
            return None
    except Exception as e:
        print(f"Ocurrió un error en encontrar_y_clicar: {e}")
        return None

def encontrar_y_clicar_veces(imagen_plantilla, numero_de_clics, confianza=0.8, region=None):
    """Busca y hace clic en una imagen un número específico de veces."""
    coordenadas = encontrar_y_clicar(imagen_plantilla, confianza, realizar_clic=False, region=region)
    if coordenadas:
        print(f"Imagen encontrada. Haciendo clic {numero_de_clics} veces...")
        pyautogui.moveTo(coordenadas, duration=0.2)
        for _ in range(numero_de_clics):
            pyautogui.click()
            time.sleep(0.1)
        print("Acción completada.")
        return True
    else:
        print(f"No se encontró la imagen '{imagen_plantilla}' para hacer clics múltiples.")
        return False

def desplazar_tienda(segundos):
    """Mantiene presionado el clic en coordenadas fijas para desplazar."""
    x_objetivo, y_objetivo = 1565, 623
    try:
        pyautogui.moveTo(x_objetivo, y_objetivo, duration=0.2)
        pyautogui.mouseDown()
        time.sleep(segundos)
        pyautogui.mouseUp()
        return True
    except Exception as e:
        print(f"Ocurrió un error en desplazar_tienda: {e}")
        return False

def encontrar_por_color_y_clicar(region, hsv_inferior, hsv_superior, umbral_area_minima):
    """
    Busca el contorno de color más grande que supere un área mínima y hace clic.
    """
    screenshot = pyautogui.screenshot(region=region)
    img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
    mascara = cv2.inRange(hsv, hsv_inferior, hsv_superior)
    
    contornos, _ = cv2.findContours(mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contornos:
        contorno_mas_grande = max(contornos, key=cv2.contourArea)
        if cv2.contourArea(contorno_mas_grande) > umbral_area_minima:
            M = cv2.moments(contorno_mas_grande)
            if M["m00"] != 0:
                cX = int(M["m10"] / M["m00"]) + region[0]
                cY = int(M["m01"] / M["m00"]) + region[1]
                pyautogui.click((cX, cY))
                print(f"Charco encontrado en ({cX}, {cY})")
                return (cX, cY)
    return None

def detectar_cambio_y_clicar(region, hsv_inferior, hsv_superior, umbral_pixeles, numero_de_clics=1, timeout_segundos=10):
    """
    Monitorea una región y hace clics múltiples cuando la cantidad de píxeles
    de un color supera un umbral.
    """
    print(f"Esperando un cambio de color. Umbral: >{umbral_pixeles} píxeles.")
    tiempo_inicio = time.time()

    while time.time() - tiempo_inicio < timeout_segundos:
        screenshot = pyautogui.screenshot(region=region)
        img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        
        hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
        mascara = cv2.inRange(hsv, hsv_inferior, hsv_superior)
        
        cantidad_pixeles = cv2.countNonZero(mascara)

        if cantidad_pixeles > umbral_pixeles:
            print(f"\n¡Cambio detectado! Realizando {numero_de_clics} clics.")
            
            x_centro = region[0] + region[2] // 2
            y_centro = region[1] + region[3] // 2
            
            # --- Bucle para hacer clics múltiples ---
            for _ in range(numero_de_clics):
                pyautogui.click(x_centro, y_centro)
                time.sleep(0.05) # Pequeña pausa entre clics
            # ----------------------------------------
            
            return True

        time.sleep(0.05)

    print("\nTiempo de espera agotado. No se detectó el cambio.")
    return False

def archivos_directorio(directorio):
    """Devuelve una lista de rutas de archivos de un directorio."""
    try:
        return [os.path.join(directorio, archivo) for archivo in os.listdir(directorio)]
    except (FileNotFoundError, NotADirectoryError) as e:
        print(f"Error al leer el directorio '{directorio}': {e}")
        return None


# --- 2. CONFIGURACIÓN DE ACCIONES (Diccionario de Reglas) ---

ACCIONES_ESPECIALES = {
    'comprar_cebo': {
        'Paso1.PNG': {'accion': 'desplazar', 'tiempo': 8},
        'Paso3.PNG': {'accion': 'clics_multiples', 'cantidad': 30}
    },
    'comprar_cana': {
        'Paso1.PNG': {'accion': 'desplazar', 'tiempo': 0.5}
    }
}

# --- 3. FUNCIONES DE SECUENCIA (Nivel Medio) ---

def ejecutar_secuencia(directorio):
    """
    Ejecuta una secuencia de pasos, aplicando reglas especiales definidas en ACCIONES_ESPECIALES.
    """
    pasos = archivos_directorio(directorio)
    if not pasos:
        return

    reglas_directorio = ACCIONES_ESPECIALES.get(directorio, {})

    for paso in pasos:
        nombre_paso = os.path.basename(paso)
        regla = reglas_directorio.get(nombre_paso)
        
        print(f"--- Ejecutando paso: {nombre_paso} ---")
        exito = False
        
        for i in range(3): # Bucle de reintentos
            time.sleep(4)
            if regla: # Si hay una regla especial para este paso
                print(f"Aplicando regla especial: {regla['accion']}")
                if regla['accion'] == 'desplazar':
                    exito = desplazar_tienda(regla['tiempo'])
                elif regla['accion'] == 'clics_multiples':
                    exito = encontrar_y_clicar_veces(paso, regla['cantidad'])
            else: # Acción por defecto (clic simple)
                if encontrar_y_clicar(paso):
                    exito = True
            
            if exito:
                break
            
            print(f"Intento {i+1}/3 fallido. Reintentando...")
            time.sleep(0.5)

        if not exito:
            print(f"Error Crítico: El paso '{nombre_paso}' falló después de 3 intentos.")
            return # Detiene la secuencia si un paso falla

    print(f"--- Secuencia del directorio '{directorio}' finalizada con éxito. ---")



# --- 4. FUNCIONES DE OBJETIVO (Nivel Alto) ---

def comprar_cebo():
    print("=== INICIANDO TAREA: COMPRAR CEBO ===")
    ejecutar_secuencia('Entrar_tienda_cebo')
    time.sleep(6)
    ejecutar_secuencia('comprar_cebo')
    
def entrar_zona_pesca():
    print("=== INICIANDO TAREA: ENTRAR A ZONA DE PESCA ===")
    ejecutar_secuencia('Entrar_zona_pesca')

def comprar_cana():
    print("=== INICIANDO TAREA: COMPRAR CAÑA ===")
    ejecutar_secuencia('Entrar_tienda_Cana')
    time.sleep(6)
    ejecutar_secuencia('comprar_cana')

def buscar_charco():
    ZONA_DE_PESCA = (340, 275, 1214, 468)
    
    # Rango de color unificado para charcos y splashes
    HSV_INFERIOR = np.array([0, 0, 250])
    HSV_SUPERIOR = np.array([130, 255, 255])
    
    # Umbrales (los únicos valores que podrías necesitar ajustar)
    UMBRAL_AREA_CHARCO = 0
    UMBRAL_PIXELES_SPLASH = 2300 # Píxeles que indican una salpicadura
    
    CLICS_AL_PICAR = 1
    # ----------------------------------------------------

    print("Buscando un charco...")
    coordenadas = encontrar_por_color_y_clicar(
        region=ZONA_DE_PESCA,
        hsv_inferior=HSV_INFERIOR,
        hsv_superior=HSV_SUPERIOR,
        umbral_area_minima=UMBRAL_AREA_CHARCO
    )

    if not coordenadas:
        print("No se encontró un charco válido.")
        return

def pescar():
    print("=== INICIANDO TAREA DE PESCA ===")
    
    # --- CONFIGURACIÓN ---
    ZONA_DE_PESCA_INICIAL = (340, 275, 1214, 468)
    HSV_INFERIOR = np.array([0, 0, 250])
    HSV_SUPERIOR = np.array([130, 255, 255])
    UMBRAL_AREA_CHARCO = 5000
    UMBRAL_PIXELES_SPLASH = 27000
    CLICS_AL_PICAR = 5
    # Relleno vertical para la nueva banda de seguimiento
    PADDING_VERTICAL = 75 
    # -------------------

    print("Buscando un charco en el área general...")
    rect_charco = encontrar_por_color_y_clicar(
        region=ZONA_DE_PESCA_INICIAL,
        hsv_inferior=HSV_INFERIOR,
        hsv_superior=HSV_SUPERIOR,
        umbral_area_minima=UMBRAL_AREA_CHARCO
    )

    if not rect_charco:
        print("No se encontró un charco válido.")
        return

    # --- Creación de la Banda de Seguimiento Horizontal ---
    x_charco, y_charco, w_charco, h_charco = rect_charco
    
    # La nueva región usará el ancho total de la zona de pesca
    x_splash = ZONA_DE_PESCA_INICIAL[0]
    w_splash = ZONA_DE_PESCA_INICIAL[2]
    
    # Calculamos la altura y posición Y de la banda
    y_splash = y_charco - PADDING_VERTICAL
    h_splash = h_charco + (PADDING_VERTICAL * 2)

    # --- Anti-salida: Ajustamos la banda para que no supere los límites ---
    # Si la banda empieza por encima del límite superior, la bajamos
    if y_splash < ZONA_DE_PESCA_INICIAL[1]:
        y_splash = ZONA_DE_PESCA_INICIAL[1]
    
    # Si la banda termina por debajo del límite inferior, la recortamos
    if (y_splash + h_splash) > (ZONA_DE_PESCA_INICIAL[1] + ZONA_DE_PESCA_INICIAL[3]):
        h_splash = (ZONA_DE_PESCA_INICIAL[1] + ZONA_DE_PESCA_INICIAL[3]) - y_splash
    # --------------------------------------------------------------------

    region_splash_final = (x_splash, y_splash, w_splash, h_splash)
    print(f"Banda de seguimiento definida: {region_splash_final}")
    
    pez_picado = detectar_cambio_y_clicar(
        region=region_splash_final, # <--- Usamos la nueva banda de seguimiento
        hsv_inferior=HSV_INFERIOR,
        hsv_superior=HSV_SUPERIOR,
        umbral_pixeles=UMBRAL_PIXELES_SPLASH,
        numero_de_clics=CLICS_AL_PICAR
    )

    if pez_picado:
        print("¡Captura finalizada!")
    else:
        print("El pez no picó.")

 


if __name__ == "__main__":
    print("Iniciando bot en 5 segundos...")
    time.sleep(2)
    pescar()
    print("=== Bot ha finalizado su tarea. ===")

