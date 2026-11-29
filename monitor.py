import csv
import json
import logging
import os
import platform
import socket
import subprocess
from datetime import datetime


def load_config(ruta="config.json"):
    with open(ruta, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_item(item):
    nombre = str(item.get("nombre", "")).strip()
    host = str(item.get("host", "")).strip()
    tipo = str(item.get("tipo", "ping")).strip().lower()
    puerto = item.get("puerto")

    if not nombre or not host:
        return False, "Registro incompleto: falta nombre o host"
    if tipo not in ("ping", "tcp"):
        return False, f"Tipo no soportado: {tipo}"
    if tipo == "tcp":
        if not isinstance(puerto, int) or not (1 <= puerto <= 65535):
            return False, f"Puerto TCP invalido: {puerto}"
    return True, "Valido"


def check_ping(host, timeout=2):
    try:
        param = "-n" if platform.system().lower() == "windows" else "-c"
        timeout_param = "-w" if platform.system().lower() == "windows" else "-W"
        timeout_val = str(timeout * 1000) if platform.system().lower() == "windows" else str(timeout)
        comando = ["ping", param, "1", timeout_param, timeout_val, host]
        resultado = subprocess.run(comando, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if resultado.returncode == 0:
            return True, "Respuesta ICMP recibida"
        return False, "Sin respuesta ICMP"
    except Exception as e:
        return False, f"Error ICMP: {e}"


def check_tcp(host, puerto, timeout=2):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        resultado = sock.connect_ex((host, int(puerto)))
        if resultado == 0:
            return True, f"Puerto {puerto} abierto"
        return False, f"Puerto {puerto} no accesible"
    except Exception as e:
        return False, f"Error TCP: {e}"
    finally:
        sock.close()


def ejecutar_monitoreo(config):
    resultados = []
    timeout = config.get("timeout", 2)
    for item in config.get("equipos", []):
        valido, msg = validate_item(item)
        nombre = item.get("nombre", "Sin nombre")
        host = item.get("host", "-")
        tipo = str(item.get("tipo", "-")).lower()
        puerto = item.get("puerto")

        if not valido:
            ok, detalle = False, msg
        elif tipo == "ping":
            ok, detalle = check_ping(host, timeout)
        else:
            ok, detalle = check_tcp(host, puerto, timeout)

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


def registrar_logs(resultados, carpeta="logs"):
    os.makedirs(carpeta, exist_ok=True)
    ruta_log = os.path.join(carpeta, "hunter_monitor.log")
    logging.basicConfig(
        filename=ruta_log,
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        encoding="utf-8"
    )
    logging.info("=== Inicio de ciclo de monitoreo ===")
    for r in resultados:
        msg = f"{r['nombre']} ({r['host']}) [{r['tipo']}] -> {r['estado']}: {r['detalle']}"
        if r["estado"] == "OK":
            logging.info(msg)
        else:
            logging.warning(msg)
    return ruta_log


def filter_results(resultados, query):
    q = query.strip().lower()
    if not q:
        return resultados
    return [
        r for r in resultados
        if q in r["nombre"].lower() or q in r["host"].lower() or q in r["estado"].lower()
    ]