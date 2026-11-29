import json
import socket
import subprocess
import platform
from datetime import datetime


def load_config(ruta="config.json"):
    with open(ruta, "r", encoding="utf-8") as f:
        return json.load(f)


def check_ping(host, timeout=2):
    param = "-n" if platform.system().lower() == "windows" else "-c"
    timeout_param = "-w" if platform.system().lower() == "windows" else "-W"
    timeout_val = str(timeout * 1000) if platform.system().lower() == "windows" else str(timeout)
    comando = ["ping", param, "1", timeout_param, timeout_val, host]
    resultado = subprocess.run(comando, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if resultado.returncode == 0:
        return True, "Respuesta ICMP recibida"
    return False, "Sin respuesta ICMP"


def check_tcp(host, puerto, timeout=2):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        resultado = sock.connect_ex((host, int(puerto)))
        if resultado == 0:
            return True, f"Puerto {puerto} abierto"
        return False, f"Puerto {puerto} no accesible"
    finally:
        sock.close()


def ejecutar_monitoreo(config):
    resultados = []
    timeout = config.get("timeout", 2)
    for item in config.get("equipos", []):
        nombre = item.get("nombre", "Sin nombre")
        host = item.get("host", "")
        tipo = item.get("tipo", "ping").lower()
        puerto = item.get("puerto")

        if tipo == "ping":
            ok, detalle = check_ping(host, timeout)
        elif tipo == "tcp":
            ok, detalle = check_tcp(host, puerto, timeout)
        else:
            ok, detalle = False, f"Tipo desconocido: {tipo}"

        resultados.append({
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "nombre": nombre,
            "host": host,
            "tipo": tipo,
            "puerto": puerto if puerto else "-",
            "estado": "OK" if ok else "FAIL",
            "detalle": detalle
        })
    return resultados

import csv
import os


def export_csv(resultados, carpeta="reports"):
    os.makedirs(carpeta, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = os.path.join(carpeta, f"reporte_{timestamp}.csv")
    campos = ["fecha", "nombre", "host", "tipo", "puerto", "estado", "detalle"]
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        writer.writerows(resultados)
    return ruta
