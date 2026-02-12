from multiprocessing import Process, Queue
import os
import time


# Rutas a los ficheros (en el mismo directorio que este script)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FICHERO_SALARIOS = os.path.join(BASE_DIR, 'salarios.txt')
FICHERO_EMPLEADOS = os.path.join(BASE_DIR, 'empleados.txt')


def proceso1_filtrar_departamento(departamento, queue_salida):

    print(f"\n[Proceso 1] Iniciando filtrado por departamento: '{departamento}'")
    
    lineas_leidas = 0
    lineas_enviadas = 0
    
    try:
        #abre el fichero de salarios para lectura
        with open(FICHERO_SALARIOS, 'r', encoding='utf-8') as f:
            for linea in f:
                linea = linea.strip()
                if not linea:
                    continue
                
                lineas_leidas += 1
                
                # Separar los campos: Nombre;Apellido;Salario;Departamento
                partes = linea.split(';')
                
                if len(partes) == 4:
                    nombre, apellido, salario, dept = partes
                    
                    # Comprobar si pertenece al departamento buscado
                    if dept.strip().lower() == departamento.strip().lower():
                        # Enviar línea sin el departamento
                        linea_sin_dept = f"{nombre};{apellido};{salario}"
                        queue_salida.put(linea_sin_dept)
                        lineas_enviadas += 1
                        print(f"[Proceso 1] Enviando: {linea_sin_dept}")
        
        # Señal de fin para indicar que no hay más datos
        queue_salida.put(None)
        
        print(f"[Proceso 1] Finalizado. Leídas: {lineas_leidas}, Enviadas: {lineas_enviadas}")
        
    except FileNotFoundError:
        print(f"[Proceso 1] Error: No se encontró el fichero {FICHERO_SALARIOS}")
        queue_salida.put(None)


def proceso2_filtrar_salario(salario_minimo, queue_entrada, queue_salida):

    print(f"\n[Proceso 2] Iniciando filtrado por salario mínimo: {salario_minimo}€")
    
    lineas_recibidas = 0
    lineas_enviadas = 0
    
    linea = queue_entrada.get()
    while linea is not None:
        lineas_recibidas += 1

        # Separar campos: Nombre;Apellido;Salario
        partes = linea.split(';')

        if len(partes) == 3:
            nombre, apellido, salario_str = partes

            try:
                salario = float(salario_str)

                # Filtrar por salario mínimo (mayor o igual)
                if salario >= salario_minimo:
                    # Enviar línea tal cual (según enunciado)
                    queue_salida.put(linea)
                    lineas_enviadas += 1
                    print(f"[Proceso 2] Enviando: {linea} (Salario: {salario}€ >= {salario_minimo}€)")
                else:
                    print(f"[Proceso 2] Descartando: {linea} (Salario: {salario}€ < {salario_minimo}€)")

            except ValueError:
                print(f"[Proceso 2] Error: Salario no válido en línea: {linea}")

        linea = queue_entrada.get()
    
    # Señal de fin para el Proceso 3
    queue_salida.put(None)
    
    print(f"[Proceso 2] Finalizado. Recibidas: {lineas_recibidas}, Enviadas: {lineas_enviadas}")


def proceso3_escribir_fichero(queue_entrada):
    
    print(f"\n[Proceso 3] Iniciando escritura en {FICHERO_EMPLEADOS}")
    
    lineas_escritas = 0
    empleados = []
    
    linea = queue_entrada.get()
    while linea is not None:
        # Separar campos: Nombre;Apellido;Salario
        partes = linea.split(';')

        if len(partes) == 3:
            nombre, apellido, salario = partes

            # Formatear según especificación: Apellido Nombre, Salario
            linea_formateada = f"{apellido} {nombre}, {salario}"
            empleados.append(linea_formateada)
            lineas_escritas += 1
            print(f"[Proceso 3] Formateando: {linea_formateada}")

        linea = queue_entrada.get()
    
    # Escribir todas las líneas en el fichero
    if empleados:
        with open(FICHERO_EMPLEADOS, 'w', encoding='utf-8') as f:
            for emp in empleados:
                f.write(emp + '\n')
        print(f"\n[Proceso 3] Fichero {FICHERO_EMPLEADOS} creado con {lineas_escritas} empleados.")
    else:
        # Crear fichero vacío si no hay empleados que cumplan los criterios
        with open(FICHERO_EMPLEADOS, 'w', encoding='utf-8') as f:
            pass
        print(f"\n[Proceso 3] No hay empleados que cumplan los criterios. Fichero vacío creado.")
    
    print(f"[Proceso 3] Finalizado. Líneas escritas: {lineas_escritas}")


if __name__ == '__main__':
    
    # Verificar que existe el fichero salarios.txt
    if not os.path.exists(FICHERO_SALARIOS):
        print(f"\nError: No se encuentra el fichero {FICHERO_SALARIOS}")
        print("Asegúrate de que salarios.txt está en la carpeta raíz del proyecto.")
        exit(1)
    
    # Mostrar contenido del fichero salarios.txt
    print("\n--- Contenido de salarios.txt ---")
    with open(FICHERO_SALARIOS, 'r', encoding='utf-8') as f:
        for linea in f:
            print(f"  {linea.strip()}")
    print("-" * 40)
    
    # =========================================================================
    # SOLICITAR DATOS AL USUARIO
    # =========================================================================
    print("\n--- INTRODUCIR DATOS ---")
    # Pedir departamento
    departamento = input("Introduce el nombre del departamento: ").strip()
        
    # Pedir salario mínimo (con validación)
    salario_minimo = None
    while salario_minimo is None:
        try:
            salario_minimo = float(input("Introduce el salario mínimo: "))
        except ValueError:
            print("Error: Introduce un número válido para el salario.")
    
    print(f"\nBuscando empleados de '{departamento}' con salario >= {salario_minimo}€")
    
    # =========================================================================
    # CREAR COLAS PARA COMUNICACIÓN ENTRE PROCESOS
    # Decisión: Queue es el medio más apropiado porque:
    # - No sabemos cuántas líneas pasarán cada filtro
    # - Los procesos se ejecutan en secuencia (P1 -> P2 -> P3)
    # - Queue es FIFO, mantiene el orden de los datos
    # =========================================================================
    
    # Cola entre Proceso 1 y Proceso 2
    queue_1_a_2 = Queue()
    
    # Cola entre Proceso 2 y Proceso 3
    queue_2_a_3 = Queue()
    
    # =========================================================================
    # CREAR Y LANZAR PROCESOS EN ORDEN
    # El orden es importante: P1 -> P2 -> P3 (cadena de filtrado)
    # =========================================================================
    
    inicio = time.time()
    
    # Crear procesos con los parámetros mínimos necesarios
    p1 = Process(target=proceso1_filtrar_departamento, args=(departamento, queue_1_a_2))
    p2 = Process(target=proceso2_filtrar_salario, args=(salario_minimo, queue_1_a_2, queue_2_a_3))
    p3 = Process(target=proceso3_escribir_fichero, args=(queue_2_a_3,))
    
    # Iniciar procesos en orden
    print("\n" + "-" * 70)
    print("EJECUTANDO PROCESOS")
    print("-" * 70)
    
    p1.start()
    p2.start()
    p3.start()
    
    # =========================================================================
    # ESPERAR A QUE TERMINEN TODOS LOS PROCESOS
    # join() bloquea hasta que el proceso termine
    # =========================================================================
    
    p1.join()
    p2.join()
    p3.join()
    
    fin = time.time()
    
    # =========================================================================
    # MOSTRAR RESULTADOS
    # =========================================================================
    print("\n" + "=" * 70)
    print("RESULTADO FINAL")
    print("=" * 70)
    
    print(f"\nTiempo de ejecución: {fin - inicio:.4f} segundos")
    
    # Mostrar contenido del fichero empleados.txt
    print(f"\n--- Contenido de {FICHERO_EMPLEADOS} ---")
    if os.path.exists(FICHERO_EMPLEADOS):
        with open(FICHERO_EMPLEADOS, 'r', encoding='utf-8') as f:
            contenido = f.read()
            if contenido.strip():
                print(contenido)
            else:
                print("(Fichero vacío - ningún empleado cumple los criterios)")
    else:
        print("(Fichero no creado)")
    
    print("-" * 40)
    print("\nPrograma finalizado correctamente.")
    print("=" * 70)