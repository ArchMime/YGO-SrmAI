import os
import json
import struct

def leer_inventario_sav(ruta_sav, ruta_json="src/database/cartas_wct2006.json"):
    if not os.path.exists(ruta_sav):
        print(f"Error: No se encuentra el archivo de guardado en {ruta_sav}")
        return
    if not os.path.exists(ruta_json):
        print(f"Error: No se encuentra la base de datos de cartas en {ruta_json}")
        return

    with open(ruta_json, "r", encoding="utf-8") as f:
        db_cartas = json.load(f)

    with open(ruta_sav, "rb") as f:
        sav_data = f.read()

    INICIO_BAUL = 0x00008
    FIN_BAUL = 0x01069
    BYTES_POR_REGISTRO = 2
    
    print("=== PROCESANDO INVENTARIO FIEL DEL BAÚL (.SAV) ===")
    print(f"Ruta SAV: {ruta_sav}")
    print("-" * 75)
    print(f"{'ID':<6} | {'Nombre (Español)':<42} | {'Cantidad Total'}")
    print("-" * 75)

    cursor = INICIO_BAUL
    id_interno = 1
    total_cartas_poseidas = 0

    while cursor < FIN_BAUL:
        registro_bytes = sav_data[cursor:cursor+BYTES_POR_REGISTRO]
        if len(registro_bytes) < 2:
            break
            
        # Aislamos el byte de la derecha (Little Endian)
        byte_control = registro_bytes[1]
        # Extraemos el nibble inferior (los 4 bits más bajos)
        nibble_inferior = byte_control & 0x0F
        
        # Mapeo matemático inverso descubierto por ingeniería empírica:
        # 3 -> 0 copias, 1 -> 1 copia, 2 -> 2 copias, 0 -> 3 copias
        if nibble_inferior == 3:
            cantidad_real = 0
        elif nibble_inferior == 1:
            cantidad_real = 1
        elif nibble_inferior == 2:
            cantidad_real = 2
        elif nibble_inferior == 0:
            cantidad_real = 3
        else:
            cantidad_real = 0  # Resguardo para valores nulos o corruptos

        if cantidad_real > 0:
            str_id = str(id_interno)
            if str_id in db_cartas:
                nombre_es = db_cartas[str_id]["nombre_es"]
                
                # Limitamos al catálogo real de la base de datos jugable
                if id_interno <= 2083 and not nombre_es.startswith("Ranura"):
                    print(f"{id_interno:<6} | {nombre_es:<42} | {cantidad_real} copias")
                    total_cartas_poseidas += cantidad_real
            
        id_interno += 1
        cursor += BYTES_POR_REGISTRO

    print("-" * 75)
    print(f"[¡SISTEMA SINCRONIZADO!] Total de cartas físicas en tu posesión: {total_cartas_poseidas}")

if __name__ == "__main__":
    ruta_sav_ejemplo = "Ygo-roms-save/Yu-Gi-Oh! - Ultimate Masters Edition [E].sav"
    leer_inventario_sav(ruta_sav_ejemplo)
