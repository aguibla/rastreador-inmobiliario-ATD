# -*- coding: utf-8 -*-
"""
Created on Tue Dec  8 13:44:33 2026

@author: alvar
"""
# -*- coding: utf-8 -*-
"""
CLIENTE - Rastreador de Oportunidades Inmobiliarias (CV)
Asignatura: Adquisición y Transmisión de Datos (ATD) - Entregable 4
"""

import json
import struct
import socket
import pandas as pd
import matplotlib.pyplot as plt

HOST = "127.0.0.1"
PORT = 5000

MERCADOS_DISPONIBLES = ["Valencia", "Pueblos Valencia", "Alicante", "Castellón"]


# ==============================================================================
# UTILIDADES DE SOCKETS
# ==============================================================================

def enviar_mensaje(sock, diccionario):
    datos = json.dumps(diccionario, ensure_ascii=False).encode("utf-8")
    cabecera = struct.pack("!I", len(datos))
    sock.sendall(cabecera + datos)


def recibir_exacto(sock, n_bytes):
    buffer = bytearray()
    while len(buffer) < n_bytes:
        paquete = sock.recv(n_bytes - len(buffer))
        if not paquete:
            return None
        buffer.extend(paquete)
    return bytes(buffer)


def recibir_mensaje(sock):
    cabecera = recibir_exacto(sock, 4)
    if not cabecera:
        return None
    longitud = struct.unpack("!I", cabecera)[0]
    datos = recibir_exacto(sock, longitud)
    return json.loads(datos.decode("utf-8")) if datos else None


# ==============================================================================
# VISUALIZACIÓN (Fase 3)
# ==============================================================================

def mostrar_panel_visual(df_mercado, oportunidades, titulo):
    print("\n[CLIENTE - Visualización] Generando panel gráfico (cierra la ventana para continuar)...")
    resumen = df_mercado.groupby("Zona")["Precio_m2"].mean().sort_values()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle(f"Oportunidades Inmobiliarias en Tiempo Real - {titulo}", fontsize=14, fontweight="bold")

    resumen.plot(kind="barh", color="#2b5c8f", ax=ax1)
    ax1.set_title("Precio Medio por Zona (€/m²)")
    ax1.set_xlabel("€ / m²")
    ax1.grid(axis="x", linestyle="--", alpha=0.6)

    if not oportunidades.empty:
        top5 = oportunidades.head(5).copy()
        etiquetas = [f"{row['Zona']}\n(-{row['Descuento_%']}%)" for _, row in top5.iterrows()]
        x = range(len(top5))
        ax2.bar([i - 0.18 for i in x], top5["Media_Zona_m2"], width=0.35, label="Media Zona (€/m²)", color="#d9534f")
        ax2.bar([i + 0.18 for i in x], top5["Precio_m2"], width=0.35, label="Oportunidad (€/m²)", color="#5cb85c")
        ax2.set_xticks(list(x))
        ax2.set_xticklabels(etiquetas, fontsize=9)
        ax2.set_title("Top 5 Oportunidades Detectadas")
        ax2.set_ylabel("€ / m²")
        ax2.legend()
        ax2.grid(axis="y", linestyle="--", alpha=0.6)
    else:
        ax2.text(0.5, 0.5, "Sin descuentos >= 10% en esta consulta", ha="center", va="center")

    plt.tight_layout()
    plt.show()


# ==============================================================================
# EJECUCIÓN PRINCIPAL DEL CLIENTE (Con bucle de consultas)
# ==============================================================================

def consultar_servidor(mercado_elegido):
    print(f"\n[CLIENTE] Conectando con el servidor en {HOST}:{PORT}...")
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.connect((HOST, PORT))
            print(f"[CLIENTE] Enviando petición para '{mercado_elegido}'. Esperando scraping y filtrado...")
            enviar_mensaje(sock, {"mercado": mercado_elegido})
            return recibir_mensaje(sock)
    except ConnectionRefusedError:
        print("\n[!] Error: No se puede conectar al servidor. Asegúrate de ejecutar primero 'servidor.py'.")
        return None
    except Exception as e:
        print(f"\n[!] Error de comunicación con el servidor: {e}")
        return None


def explorar_resultados(df_limpio, mercado_elegido):
    zonas = sorted(df_limpio["Zona"].unique())

    while True:
        print(f"\nZonas detectadas en {mercado_elegido}: {', '.join(zonas)}")
        zona_filtro = input("2. Pulsa Enter para ver todas, escribe una zona o 'volver' para otro mercado: ").strip()

        if zona_filtro.lower() == "volver":
            break

        if zona_filtro:
            df_analisis = df_limpio[df_limpio["Zona"].str.lower() == zona_filtro.lower()]
            if df_analisis.empty:
                print(f"[!] No se encontraron inmuebles en la zona '{zona_filtro}'. Prueba con una de la lista.")
                continue
            titulo_grafico = f"{mercado_elegido} ({df_analisis['Zona'].iloc[0]})"
        else:
            df_analisis = df_limpio
            titulo_grafico = mercado_elegido

        oportunidades = df_analisis[df_analisis["Descuento_%"] >= 10.0].sort_values(by="Descuento_%", ascending=False)

        print(f"\n--- RESUMEN EN TIEMPO REAL: {titulo_grafico.upper()} ---")
        print(f"Total inmuebles analizados: {len(df_analisis)} | Oportunidades (>=10% dto): {len(oportunidades)}\n")
        cols = ["Portal", "Zona", "Precio", "Metros", "Precio_m2", "Media_Zona_m2", "Descuento_%"]
        tabla = oportunidades[cols].head(10) if not oportunidades.empty else df_analisis[cols].head(10)
        print(tabla.to_string(index=False))

        mostrar_panel_visual(df_limpio, oportunidades, titulo_grafico)


def ejecutar_cliente():
    while True:
        for idx, m in enumerate(MERCADOS_DISPONIBLES, 1):
            print(f"  {idx}. {m}")
        print("  0. Salir")

        eleccion = input("\n1. Selecciona el mercado a rastrear [0-4, Enter=1]: ").strip()
        if eleccion == "0":
            print("Saliendo del rastreador. ¡Hasta pronto!")
            break

        indice = int(eleccion) - 1 if eleccion.isdigit() and 1 <= int(eleccion) <= len(MERCADOS_DISPONIBLES) else 0
        mercado_elegido = MERCADOS_DISPONIBLES[indice]

        respuesta = consultar_servidor(mercado_elegido)
        if not respuesta:
            continue

        if respuesta.get("estado") != "ok":
            print(f"\n[!] Error recibido del servidor: {respuesta.get('mensaje')}")
            continue

        df_limpio = pd.DataFrame(respuesta["datos"])
        print(f"[CLIENTE] Datos recibidos del servidor: {len(df_limpio)} inmuebles válidos (de {respuesta['registros_bruto']} en bruto).")

        if df_limpio.empty:
            print("\n[!] No se obtuvieron inmuebles válidos en esta consulta.")
            continue

        explorar_resultados(df_limpio, mercado_elegido)


if __name__ == "__main__":
    ejecutar_cliente()