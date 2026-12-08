# -*- coding: utf-8 -*-
"""
Created on Tue Dec  2 13:49:20 2026

@author: alvar
"""
#SERVIDOR

import re
import time
import json
import struct
import socket
import difflib
import unicodedata
from datetime import datetime
from bs4 import BeautifulSoup
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

HOST = "127.0.0.1"
PORT = 5000

MERCADOS = {
    "Valencia": {
        "todopisos": [
            ("Valencia", ["https://www.todopisos.es/comprar/piso/valencia/todas-las-zonas"])
        ],
        "housfy": [
            ("Valencia", [
                "https://housfy.com/venta-inmuebles/valencia/valencia",
                "https://housfy.com/venta-inmuebles/valencia",
            ])
        ],
        "zonas_ref": [
            "Ruzafa", "Ciutat Vella", "Eixample", "Extramurs", "Campanar",
            "La Saïdia", "El Pla del Real", "L'Olivereta", "Patraix", "Jesús",
            "Quatre Carreres", "Poblats Marítims", "El Cabanyal", "Malvarrosa",
            "Camins al Grau", "Algirós", "Benimaclet", "Rascanya", "Benicalap",
            "Mestalla", "Ayora", "Arrancapins", "Monteolivete", "Valencia"
        ],
    },
    "Pueblos Valencia": {
        "todopisos": [
            ("Torrent", ["https://www.todopisos.es/comprar/piso/valencia/torrent"]),
            ("Paterna", ["https://www.todopisos.es/comprar/piso/valencia/paterna"]),
            ("Mislata", ["https://www.todopisos.es/comprar/piso/valencia/mislata"]),
            ("Burjassot", ["https://www.todopisos.es/comprar/piso/valencia/burjassot"]),
            ("Alboraya", ["https://www.todopisos.es/comprar/piso/valencia/alboraya"]),
            ("Xirivella", ["https://www.todopisos.es/comprar/piso/valencia/xirivella"]),
        ],
        "housfy": [
            ("Torrent", [
                "https://housfy.com/venta-inmuebles/valencia/torrent",
                "https://housfy.com/venta-inmuebles/torrent",
            ]),
            ("Paterna", [
                "https://housfy.com/venta-inmuebles/valencia/paterna",
                "https://housfy.com/venta-inmuebles/paterna",
            ]),
            ("Mislata", [
                "https://housfy.com/venta-inmuebles/valencia/mislata",
                "https://housfy.com/venta-inmuebles/mislata",
            ]),
            ("Burjassot", [
                "https://housfy.com/venta-inmuebles/valencia/burjassot",
                "https://housfy.com/venta-inmuebles/burjassot",
            ]),
            ("Alboraya", [
                "https://housfy.com/venta-inmuebles/valencia/alboraya",
                "https://housfy.com/venta-inmuebles/alboraya",
            ]),
            ("Xirivella", [
                "https://housfy.com/venta-inmuebles/valencia/xirivella",
                "https://housfy.com/venta-inmuebles/xirivella",
            ]),
        ],
        "zonas_ref": [
            "Torrent", "Paterna", "Mislata", "Burjassot", "Alboraya", "Xirivella"
        ],
    },
    "Alicante": {
        "todopisos": [
            ("Alicante", ["https://www.todopisos.es/comprar/piso/alicante/todas-las-zonas"])
        ],
        "housfy": [
            ("Alicante", [
                "https://housfy.com/venta-inmuebles/alicante/alicante-alacant",
                "https://housfy.com/venta-inmuebles/alicante",
                "https://housfy.com/venta-inmuebles/alacant",
            ])
        ],
        "zonas_ref": [
            "Centro", "Playa de San Juan", "Cabo de las Huertas", "Albufereta",
            "Ensanche-Diputación", "Benalúa", "Carolinas", "San Blas",
            "Altozano", "Campoamor", "Pla del Bon Repòs", "Babel", "Florida",
            "Los Ángeles", "Gran Vía", "Pau 5", "Vistahermosa", "San Gabriel",
            "Alicante"
        ],
    },
    "Castellón": {
        "todopisos": [
            ("Castellón", ["https://www.todopisos.es/comprar/piso/castellon/todas-las-zonas"])
        ],
        "housfy": [
            ("Castellón", [
                "https://housfy.com/venta-inmuebles/castellon/castellon-de-la-plana",
                "https://housfy.com/venta-inmuebles/castellon",
                "https://housfy.com/venta-inmuebles/castello",
            ])
        ],
        "zonas_ref": [
            "Centro", "Grao de Castellón", "Sensal", "Ronda Magdalena",
            "Ronda Mijares", "Norte", "Sur", "Este", "Oeste", "Universidad",
            "Pau Gumbau", "Fadrell", "Lledó", "Benadressa",
            "Castellón de la Plana", "Castellón"
        ],
    },
}

ALIAS_ZONAS = {
    # Valencia (variantes y sub-barrios -> zona limpia)
    "russafa": "Ruzafa",
    "el carmen": "Ciutat Vella", "el carme": "Ciutat Vella", "la seu": "Ciutat Vella",
    "velluters": "Ciutat Vella", "sant francesc": "Ciutat Vella", "el mercat": "Ciutat Vella",
    "gran via": "Eixample", "pla del remei": "Eixample",
    "el botanic": "Extramurs", "la petxina": "Extramurs", "la roqueta": "Extramurs",
    "nou campanar": "Campanar", "sant pau": "Campanar", "el calvari": "Campanar",
    "marxalenes": "La Saïdia", "morvedre": "La Saïdia", "trinitat": "La Saïdia", "tormos": "La Saïdia",
    "nou moles": "L'Olivereta", "tres forques": "L'Olivereta", "soternes": "L'Olivereta", "fuensanta": "L'Olivereta",
    "san isidro": "Patraix", "sant isidre": "Patraix", "vara de quart": "Patraix", "safranar": "Patraix", "favara": "Patraix",
    "la raiosa": "Jesús", "hort de senabre": "Jesús", "creu coberta": "Jesús", "sant marcelli": "Jesús",
    "malilla": "Quatre Carreres", "en corts": "Quatre Carreres", "na rovella": "Quatre Carreres", "fuente de san luis": "Quatre Carreres",
    "cabanyal": "El Cabanyal", "canyamelar": "El Cabanyal", "el grau": "Poblats Marítims", "grao": "Poblats Marítims", "natzaret": "Poblats Marítims",
    "penya-roja": "Camins al Grau", "creu del grau": "Camins al Grau", "albors": "Camins al Grau",
    "ciutat jardi": "Algirós", "amistat": "Algirós", "vega baixa": "Algirós", "la carrasca": "Algirós",
    "orriols": "Rascanya", "torrefiel": "Rascanya", "els orriols": "Rascanya",
    "ciutat fallera": "Benicalap", "benimamet": "Benicalap",
    # Alicante
    "san juan": "Playa de San Juan", "cabo huertas": "Cabo de las Huertas",
    "carolinas altas": "Carolinas", "carolinas bajas": "Carolinas", "pla": "Pla del Bon Repòs",
    # Castellón
    "grau": "Grao de Castellón", "el grao": "Grao de Castellón", "uji": "Universidad",
}


# ==============================================================================
# UTILIDADES DE SOCKETS (Envío seguro con cabecera de tamaño)
# ==============================================================================

def enviar_mensaje(conn, diccionario):
    """Serializa un diccionario a JSON y lo envía precedido de su tamaño (4 bytes)."""
    datos = json.dumps(diccionario, ensure_ascii=False).encode("utf-8")
    cabecera = struct.pack("!I", len(datos))
    conn.sendall(cabecera + datos)


def recibir_exacto(conn, n_bytes):
    """Lee exactamente n_bytes del socket."""
    buffer = bytearray()
    while len(buffer) < n_bytes:
        paquete = conn.recv(n_bytes - len(buffer))
        if not paquete:
            return None
        buffer.extend(paquete)
    return bytes(buffer)


def recibir_mensaje(conn):
    """Recibe un mensaje JSON precedido de su tamaño (4 bytes)."""
    cabecera = recibir_exacto(conn, 4)
    if not cabecera:
        return None
    longitud = struct.unpack("!I", cabecera)[0]
    datos = recibir_exacto(conn, longitud)
    return json.loads(datos.decode("utf-8")) if datos else None


# ==============================================================================
# UTILIDADES DE TEXTO Y DETECCIÓN DE ZONAS
# ==============================================================================

def quitar_tildes(texto):
    """Elimina tildes y pasa a minúsculas para comparar nombres de barrios."""
    normalizado = unicodedata.normalize("NFD", str(texto))
    sin_tildes = "".join(c for c in normalizado if unicodedata.category(c) != "Mn")
    return sin_tildes.lower().strip()


def limpiar_texto(texto):
    return re.sub(r"\s+", " ", texto.replace("\xa0", " ")).strip()


def extraer_precios(texto):
    return re.findall(r"(\d{1,3}(?:\.\d{3})+|\d{5,7})\s*€", texto)


def extraer_metros(texto):
    match = re.search(r"(\d+(?:[.,]\d+)?)\s*m\s*[²2]", texto, re.IGNORECASE)
    return float(match.group(1).replace(",", ".")) if match else None


def detectar_zona_en_texto(texto_tarjeta, zonas_ref, zona_por_defecto):
    """
    Busca primero en el diccionario de alias/sub-barrios y luego en las zonas
    de referencia (ordenadas de mayor a menor longitud para evitar falsos positivos).
    """
    texto_norm = quitar_tildes(texto_tarjeta)

    # 1. Buscar alias y sub-barrios (ej. Russafa -> Ruzafa, Orriols -> Rascanya)
    for alias in sorted(ALIAS_ZONAS.keys(), key=len, reverse=True):
        if re.search(rf"\b{re.escape(alias)}\b", texto_norm):
            zona_destino = ALIAS_ZONAS[alias]
            if zona_destino in zonas_ref:
                return zona_destino

    # 2. Buscar zonas de referencia específicas
    zonas_especificas = sorted(zonas_ref[:-1], key=len, reverse=True)
    for ref in zonas_especificas:
        ref_norm = quitar_tildes(ref)
        if re.search(rf"\b{re.escape(ref_norm)}\b", texto_norm):
            return ref

    return zona_por_defecto


def extraer_texto_oculto(bloque):
    """Extrae texto útil de enlaces (href) e imágenes (alt/title) dentro de la tarjeta."""
    partes = []
    enlaces = ([bloque] if bloque.name == "a" else []) + bloque.find_all("a", href=True)
    for a in enlaces:
        href = a.get("href", "")
        partes.append(re.sub(r"[-_/]+", " ", href))

    for img in bloque.find_all("img"):
        if img.get("alt"):
            partes.append(img["alt"])
        if img.get("title"):
            partes.append(img["title"])

    return " ".join(partes)


# ==============================================================================
# FASE 1: WEB SCRAPING CON SELENIUM
# ==============================================================================

def crear_navegador():
    opciones = Options()
    opciones.add_argument("--disable-blink-features=AutomationControlled")
    opciones.add_argument("--start-maximized")
    opciones.add_experimental_option("excludeSwitches", ["enable-automation"])
    opciones.add_experimental_option("useAutomationExtension", False)
    return webdriver.Chrome(options=opciones)


def aceptar_cookies(driver):
    try:
        botones = driver.find_elements(
            By.XPATH,
            "//button[contains(translate(., 'ACEPTAR', 'aceptar'), 'aceptar') or contains(translate(., 'ACCEPT', 'accept'), 'accept')]"
        )
        for btn in botones:
            if btn.is_displayed():
                btn.click()
                time.sleep(1)
                break
    except Exception:
        pass


def scrapear_url(driver, url, portal, mercado, zona_por_defecto, zonas_ref):
    fecha_hoy = datetime.now().strftime("%Y-%m-%d %H:%M")
    encontrados_por_clave = {}  # {(precio, metros): tupla_resultado}

    try:
        driver.get(url)
        time.sleep(5)
        aceptar_cookies(driver)

        for paso in [0.3, 0.6, 0.9]:
            driver.execute_script(f"window.scrollTo(0, document.body.scrollHeight * {paso});")
            time.sleep(1.5)

        soup = BeautifulSoup(driver.page_source, "html.parser")
        candidatos = soup.find_all(["article", "li", "div", "a", "section"])

        for bloque in candidatos:
            texto = limpiar_texto(bloque.get_text(" ", strip=True))
            if len(texto) < 15:
                continue

            precios = extraer_precios(texto)
            if len(precios) != 1:
                continue

            metros = extraer_metros(texto)
            if metros is None:
                continue

            precio = float(precios[0].replace(".", ""))
            clave = (precio, metros)

            # 1. Buscar zona en el bloque actual (texto + href + alt)
            texto_completo = f"{texto} {extraer_texto_oculto(bloque)}"
            zona = detectar_zona_en_texto(texto_completo, zonas_ref, zona_por_defecto)

            # 2. Si salió la zona genérica, mirar también en el contenedor padre inmediato
            if zona == zona_por_defecto and bloque.parent:
                texto_padre = limpiar_texto(bloque.parent.get_text(" ", strip=True))
                # Solo usamos el padre si no es un contenedor gigante con muchos anuncios
                if len(extraer_precios(texto_padre)) <= 2:
                    texto_padre_completo = f"{texto_padre} {extraer_texto_oculto(bloque.parent)}"
                    zona = detectar_zona_en_texto(texto_padre_completo, zonas_ref, zona_por_defecto)

            # 3. Guardar o actualizar si antes tenía la zona genérica y ahora encontramos barrio
            if clave not in encontrados_por_clave:
                encontrados_por_clave[clave] = (portal, mercado, zona, precio, metros, fecha_hoy)
            elif encontrados_por_clave[clave][2] == zona_por_defecto and zona != zona_por_defecto:
                encontrados_por_clave[clave] = (portal, mercado, zona, precio, metros, fecha_hoy)

    except Exception as e:
        print(f"   [Aviso] Error al rastrear {portal} ({url}): {e}")

    return list(encontrados_por_clave.values())


def extraer_datos_portales(mercado_elegido):
    print(f"\n[SERVIDOR - Fase 1] Rastreando {mercado_elegido.upper()}...")
    config = MERCADOS[mercado_elegido]
    zonas_ref = config["zonas_ref"]
    viviendas = []
    driver = crear_navegador()

    try:
        for portal_key, nombre_portal in [("todopisos", "TodoPisos"), ("housfy", "Housfy")]:
            for zona_defecto, lista_urls in config[portal_key]:
                encontrados = []
                for url in lista_urls:
                    encontrados = scrapear_url(
                        driver, url, nombre_portal, mercado_elegido, zona_defecto, zonas_ref
                    )
                    if encontrados:
                        break
                print(f" -> {nombre_portal} ({zona_defecto}): {len(encontrados)} inmuebles detectados")
                viviendas.extend(encontrados)
    finally:
        driver.quit()

    print(f" -> Total en bruto recolectados: {len(viviendas)}")
    return viviendas


# ==============================================================================
# FASE 2: FILTRADO, HOMOGENEIZACIÓN Y CÁLCULO DE OPORTUNIDADES
# ==============================================================================

def homogeneizar_zona(zona_sucia, zonas_referencia):
    limpia_norm = quitar_tildes(zona_sucia)

    # Coincidencia directa ignorando tildes y mayúsculas
    for ref in sorted(zonas_referencia[:-1], key=len, reverse=True):
        if quitar_tildes(ref) in limpia_norm:
            return ref

    # Respaldo por similitud con difflib
    mapa_norm = {quitar_tildes(ref): ref for ref in zonas_referencia}
    coincidencia = difflib.get_close_matches(limpia_norm, list(mapa_norm.keys()), n=1, cutoff=0.6)
    return mapa_norm[coincidencia[0]] if coincidencia else zonas_referencia[-1]


def procesar_datos(viviendas, mercado_elegido):
    print("[SERVIDOR - Fase 2] Filtrando y homogeneizando datos con Pandas...")
    columnas = ["Portal", "Mercado", "Zona", "Precio", "Metros", "Fecha"]
    df = pd.DataFrame(viviendas, columns=columnas)

    if df.empty:
        return df

    df["Precio"] = pd.to_numeric(df["Precio"], errors="coerce")
    df["Metros"] = pd.to_numeric(df["Metros"], errors="coerce")
    df = df.dropna(subset=["Precio", "Metros", "Zona"])

    zonas_ref = MERCADOS[mercado_elegido]["zonas_ref"]
    df["Zona"] = df["Zona"].apply(lambda z: homogeneizar_zona(z, zonas_ref))
    df = df.drop_duplicates(subset=["Mercado", "Zona", "Precio", "Metros"])

    filtro = (
        (df["Precio"] >= 40000) & (df["Precio"] <= 2500000) &
        (df["Metros"] >= 30) & (df["Metros"] <= 500)
    )
    df_limpio = df[filtro].copy()
    df_limpio["Precio_m2"] = (df_limpio["Precio"] / df_limpio["Metros"]).round(2)

    if not df_limpio.empty:
        df_limpio["Media_Zona_m2"] = df_limpio.groupby("Zona")["Precio_m2"].transform("mean").round(2)
        df_limpio["Descuento_%"] = (
            ((df_limpio["Media_Zona_m2"] - df_limpio["Precio_m2"]) / df_limpio["Media_Zona_m2"]) * 100
        ).round(1)

    print(f" -> Inmuebles válidos tras limpieza: {len(df_limpio)}")
    return df_limpio


# ==============================================================================
# BUCLE PRINCIPAL DEL SERVIDOR TCP (Tolerante a fallos)
# ==============================================================================

def iniciar_servidor():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen()
        print("===================================================================")
        print(f"   SERVIDOR INMOBILIARIO ACTIVO EN {HOST}:{PORT} (Ctrl+C para salir)")
        print("===================================================================")

        try:
            while True:
                conn, addr = s.accept()
                with conn:
                    print(f"\n[+] Cliente conectado desde {addr}")
                    try:
                        peticion = recibir_mensaje(conn)

                        if not peticion or "mercado" not in peticion:
                            enviar_mensaje(conn, {"estado": "error", "mensaje": "Petición inválida"})
                            continue

                        mercado = peticion["mercado"]
                        if mercado not in MERCADOS:
                            enviar_mensaje(conn, {"estado": "error", "mensaje": f"Mercado '{mercado}' no soportado"})
                            continue

                        viviendas_bruto = extraer_datos_portales(mercado)
                        df_resultado = procesar_datos(viviendas_bruto, mercado)

                        respuesta = {
                            "estado": "ok",
                            "mercado": mercado,
                            "registros_bruto": len(viviendas_bruto),
                            "datos": df_resultado.to_dict(orient="records")
                        }

                        enviar_mensaje(conn, respuesta)
                        print(f"[+] Respuesta enviada al cliente ({len(df_resultado)} registros). Esperando nueva conexión...")

                    except (ConnectionResetError, BrokenPipeError):
                        print(f"   [Aviso] El cliente {addr} cerró la conexión antes de tiempo.")
                    except Exception as e:
                        print(f"   [Error interno] Fallo atendiendo a {addr}: {e}")
                        try:
                            enviar_mensaje(conn, {"estado": "error", "mensaje": str(e)})
                        except Exception:
                            pass

        except KeyboardInterrupt:
            print("\n[SERVIDOR] Apagado manual detectado. Cerrando socket...")


if __name__ == "__main__":
    iniciar_servidor()