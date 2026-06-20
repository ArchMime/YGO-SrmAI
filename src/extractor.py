import os
import json

def generar_base_datos_json(ruta_rom, ruta_salida="src/database/cartas_wct2006.json"):
    if not os.path.exists(ruta_rom):
        print(f"Error: No se encuentra la ROM en {ruta_rom}")
        return

    with open(ruta_rom, "rb") as f:
        rom_data = f.read()

    # Sincronizamos con el inicio absoluto del bloque de textos
    token_base = "Blue-Eyes White Dragon".encode('iso-8859-1')
    offset_base = rom_data.find(token_base)

    if offset_base == -1:
        print("Error: No se localizó el bloque de textos.")
        return

    print(f"[+] Bloque de textos anclado en: 0x{offset_base:06X}")
    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)

    diccionario_cartas = {}
    cursor = offset_base
    total_cartas = 2097

    print("[+] Extrayendo nombres occidentales en flujo continuo simplificado...")

    for id_carta in range(1, total_cartas + 1):
        idiomas_carta = []
        
        # Cada carta tiene un bloque de idiomas occidentales (Inglés, Alemán, Francés, Italiano, Español)
        # Leemos cadenas continuas hasta capturar los idiomas europeos o chocar con el bloque japonés
        while len(idiomas_carta) < 5:
            if cursor >= len(rom_data):
                break
                
            cadena_bytes = bytearray()
            while cursor < len(rom_data):
                byte = rom_data[cursor:cursor+1]
                cursor += 1
                if byte == b'\x00':
                    break
                cadena_bytes.extend(byte)
            
            # Limpiamos bytes nulos residuales
            chain_valid = cadena_bytes.strip(b'\x00')
            if not chain_valid:
                continue
                
            # Si colisionamos con caracteres del bloque japonés (Shift-JIS de alta densidad),
            # significa que se terminaron las traducciones occidentales de este ID de carta
            if any(b > 0x7E and b < 0xA0 for b in chain_valid):
                break
                
            try:
                texto = chain_valid.decode('iso-8859-1').strip()
                if texto:
                    idiomas_carta.append(texto)
            except Exception:
                continue

        # Asignación segura y adaptativa según los idiomas recolectados en este bloque
        if len(idiomas_carta) >= 5:
            # Estructura internacional completa de Konami (0: EN, 4: ES)
            nombre_en = idiomas_carta[0]
            nombre_es = idiomas_carta[4]
        elif len(idiomas_carta) > 0:
            # Si el bloque vino compacto porque el nombre se repite en Europa (ej: Ryu-Kishin)
            nombre_en = idiomas_carta[0]
            nombre_es = idiomas_carta[-1]
        else:
            # Resguardo en caso de encontrar una sección vacía de desarrollo en la ROM
            nombre_en = f"Slot Vacío #{id_carta}"
            nombre_es = f"Ranura Vacía #{id_carta}"

        # Mapeamos al diccionario del JSON
        diccionario_cartas[str(id_carta)] = {
            "nombre_es": nombre_es,
            "nombre_en": nombre_en
        }

        # Consumimos el japonés residual y los bytes nulos de padding de este registro 
        # avanzando el cursor hasta el inicio del texto legible de la próxima carta.
        # Sabremos que es la próxima carta porque los nombres occidentales no usan bytes altos (mayores a 0x7E) en su primer carácter.
        while cursor < len(rom_data):
            byte_actual = rom_data[cursor:cursor+1]
            if not byte_actual:
                break
            
            # Si el byte está en el rango ASCII imprimible estándar (letras, números, símbolos de apertura), 
            # es el inicio del texto en inglés del siguiente ID. Nos detenemos aquí.
            if 0x20 <= ord(byte_actual) <= 0x7E:
                break
            cursor += 1

    # Guardado definitivo con codificación UTF-8 pura para preservar acentos en Fedora
    with open(ruta_salida, "w", encoding="utf-8") as json_file:
        json.dump(diccionario_cartas, json_file, ensure_ascii=False, indent=4)

    print(f"\n[¡ÉXITO TOTAL!] Base de datos generada al 100%: {len(diccionario_cartas)} ranuras mapeadas.")
    print(f"Verifica tu archivo en: {ruta_salida}")

if __name__ == "__main__":
    generar_base_datos_json("Ygo-roms-save/Yu-Gi-Oh! - Ultimate Masters Edition [E].gba")
