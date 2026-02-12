from multiprocessing import Pool
import random
import os
import time


# Mes fijo: siempre trabajamos con diciembre
MES = 12

# Rutas a los ficheros (en el mismo directorio que este script)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FICHERO_MAXIMAS = os.path.join(BASE_DIR, 'maximas.txt')
FICHERO_MINIMAS = os.path.join(BASE_DIR, 'minimas.txt')


def ruta_fichero_dia(dia):
    # Construye el nombre del fichero a partir del día: DD-MM.txt
    return os.path.join(BASE_DIR, f"{dia:02d}-{MES:02d}.txt")


def proceso1_generar_temperaturas(dia):
    # Generar 24 temperaturas aleatorias (una por hora) entre 0 y 20°C con 2 decimales
    temperaturas = [round(random.uniform(0, 20), 2) for _ in range(24)]

    # Escribir cada temperatura en una línea del fichero DD-MM.txt
    with open(ruta_fichero_dia(dia), 'w', encoding='utf-8') as f:
        for temp in temperaturas:
            f.write(f"{temp}\n")

    print(f"[P1] Día {dia:02d}: Temperaturas generadas -> {ruta_fichero_dia(dia)}")
    return ruta_fichero_dia(dia)


def proceso2_obtener_maxima(dia):
    # Formato de fecha para escribir en maximas.txt: DD-MM
    fecha = f"{dia:02d}-{MES:02d}"

    try:
        # Leer todas las temperaturas del fichero del día, ignorando líneas vacías
        with open(ruta_fichero_dia(dia), 'r', encoding='utf-8') as f:
            temperaturas = [float(linea.strip()) for linea in f if linea.strip()]

        temp_maxima = max(temperaturas)

        # Escribir en modo append para no sobrescribir los datos de otros días
        with open(FICHERO_MAXIMAS, 'a', encoding='utf-8') as f:
            f.write(f"{fecha}:{temp_maxima}\n")

        print(f"[P2] Día {dia:02d}: Máxima = {temp_maxima}°C")

    except FileNotFoundError:
        print(f"[P2] Error: No se encontró el fichero {ruta_fichero_dia(dia)}")


def proceso3_obtener_minima(dia):
    # Formato de fecha para escribir en minimas.txt: DD-MM
    fecha = f"{dia:02d}-{MES:02d}"

    try:
        # Leer todas las temperaturas del fichero del día, ignorando líneas vacías
        with open(ruta_fichero_dia(dia), 'r', encoding='utf-8') as f:
            temperaturas = [float(linea.strip()) for linea in f if linea.strip()]

        temp_minima = min(temperaturas)

        # Escribir en modo append para no sobrescribir los datos de otros días
        with open(FICHERO_MINIMAS, 'a', encoding='utf-8') as f:
            f.write(f"{fecha}:{temp_minima}\n")

        print(f"[P3] Día {dia:02d}: Mínima = {temp_minima}°C")

    except FileNotFoundError:
        print(f"[P3] Error: No se encontró el fichero {ruta_fichero_dia(dia)}")


def limpiar_ficheros_anteriores():
    # Eliminar ficheros de temperaturas diarias de ejecuciones anteriores
    for dia in range(1, 32):
        fichero = ruta_fichero_dia(dia)
        if os.path.exists(fichero):
            os.remove(fichero)

    # Eliminar ficheros de máximas y mínimas para evitar acumulación de datos
    for fichero in (FICHERO_MAXIMAS, FICHERO_MINIMAS):
        if os.path.exists(fichero):
            os.remove(fichero)


if __name__ == '__main__':
    print("=" * 70)
    print("EXAMEN UNIDAD 2 - EJERCICIO 1: Registro de Temperaturas de Diciembre")
    print("=" * 70)

    print("\n[Main] Limpiando ficheros anteriores...")
    limpiar_ficheros_anteriores()

    # Lista de los 31 días de diciembre
    dias_diciembre = list(range(1, 32))
    inicio_total = time.time()

    # =========================================================================
    # PASO 1: Lanzar Proceso 1 (31 veces simultáneamente)
    # Decisión: Pool permite lanzar todos los procesos de forma simultánea,
    # más eficiente que crear Process individuales en un bucle secuencial.
    # =========================================================================
    print("\n" + "-" * 70)
    print("PASO 1: Generando temperaturas para los 31 días de diciembre")
    print("-" * 70)

    inicio_p1 = time.time()
    with Pool(processes=31) as pool:
        # map() aplica proceso1 a cada día de forma concurrente
        pool.map(proceso1_generar_temperaturas, dias_diciembre)
    fin_p1 = time.time()

    print(f"\n[Main] Proceso 1 completado. Tiempo: {fin_p1 - inicio_p1:.4f} segundos")
    print(f"[Main] Se han creado 31 ficheros de temperaturas.")

    # =========================================================================
    # PASO 2: Lanzar Procesos 2 y 3 (ambos 31 veces)
    # Decisión: Proceso 2 y 3 son independientes entre sí (escriben en ficheros
    # distintos), pero deben ejecutarse después del Proceso 1 (necesitan los
    # ficheros DD-MM.txt ya generados).
    # =========================================================================
    print("\n" + "-" * 70)
    print("PASO 2: Calculando máximas y mínimas para los 31 días")
    print("-" * 70)

    inicio_p2_p3 = time.time()
    with Pool(processes=31) as pool:
        # Proceso 2: calcula la máxima de cada día y la escribe en maximas.txt
        pool.map(proceso2_obtener_maxima, dias_diciembre)
    with Pool(processes=31) as pool:
        # Proceso 3: calcula la mínima de cada día y la escribe en minimas.txt
        pool.map(proceso3_obtener_minima, dias_diciembre)
    fin_p2_p3 = time.time()

    print(f"\n[Main] Procesos 2 y 3 completados. Tiempo: {fin_p2_p3 - inicio_p2_p3:.4f} segundos")

    fin_total = time.time()

    # =========================================================================
    # MOSTRAR RESULTADOS
    # =========================================================================
    print("\n" + "=" * 70)
    print("RESUMEN DE EJECUCIÓN")
    print("=" * 70)
    print(f"Tiempo total: {fin_total - inicio_total:.4f} segundos")

    # Contar ficheros de temperaturas generados (tienen '-' en el nombre)
    ficheros_temp = [f for f in os.listdir(BASE_DIR) if f.endswith('.txt') and '-' in f]
    print(f"\nFicheros de temperaturas creados: {len(ficheros_temp)}")

    print("\n--- Contenido de maximas.txt (primeras 10 líneas) ---")
    if os.path.exists(FICHERO_MAXIMAS):
        with open(FICHERO_MAXIMAS, 'r', encoding='utf-8') as f:
            lineas = f.readlines()
        for linea in sorted(lineas)[:10]:
            print(f"  {linea.strip()}")
        if len(lineas) > 10:
            print(f"  ... ({len(lineas)} líneas en total)")

    print("\n--- Contenido de minimas.txt (primeras 10 líneas) ---")
    if os.path.exists(FICHERO_MINIMAS):
        with open(FICHERO_MINIMAS, 'r', encoding='utf-8') as f:
            lineas = f.readlines()
        for linea in sorted(lineas)[:10]:
            print(f"  {linea.strip()}")
        if len(lineas) > 10:
            print(f"  ... ({len(lineas)} líneas en total)")

    print("\n--- Ejemplo: Contenido de 01-12.txt ---")
    fichero_ejemplo = ruta_fichero_dia(1)
    if os.path.exists(fichero_ejemplo):
        with open(fichero_ejemplo, 'r', encoding='utf-8') as f:
            temps = f.readlines()
        print(f"  Temperaturas del día 1 de diciembre ({len(temps)} horas):")
        for i, temp in enumerate(temps[:6]):
            print(f"    Hora {i:02d}:00 -> {temp.strip()}°C")
        print(f"    ... (24 temperaturas en total)")

    print("\n" + "=" * 70)
    print("Programa finalizado correctamente.")
    print("=" * 70)
