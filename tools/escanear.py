#!/usr/bin/env python3
"""Lanza el escaneo de la biblioteca y espera a que termine (para cron).

POST /api/escanear arranca el escaneo en segundo plano y devuelve el estado
del momento, que no dice nada del resultado (y su clave "error" vacía hace
saltar a tg_run). Aquí se sondea /api/stats hasta que acaba y se imprime una
línea limpia; sale con código 1 si el escaneo falla, 2 si no hay respuesta.

Uso: escanear.py [URL_BASE] [--raiz moode --raiz temp ...] [--espera SEG]
"""
import argparse
import json
import sys
import time
import urllib.request


def pedir(url, datos=None):
    req = urllib.request.Request(url, method="POST" if datos is not None else "GET")
    if datos is not None:
        req.add_header("Content-Type", "application/json")
        req.data = json.dumps(datos).encode()
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("base", nargs="?", default="http://localhost:8785")
    p.add_argument("--raiz", action="append", dest="raices")
    p.add_argument("--espera", type=int, default=3600, help="máximo de segundos esperando")
    a = p.parse_args()
    base = a.base.rstrip("/")
    try:
        r = pedir(f"{base}/api/escanear", {"roots": a.raices} if a.raices else {})
        if not r.get("started"):
            print("ya había un escaneo en marcha; espero a que acabe")
        limite = time.time() + a.espera
        while True:
            e = pedir(f"{base}/api/stats")["scan"]
            if not e.get("activo"):
                break
            if time.time() > limite:
                print(f"el escaneo sigue tras {a.espera} s ({e.get('fase')}, "
                      f"{e.get('hechos')}/{e.get('total')})", file=sys.stderr)
                return 2
            time.sleep(5)
    except (OSError, ValueError, KeyError) as ex:
        print(f"generos no responde: {ex}", file=sys.stderr)
        return 2
    seg = (e.get("fin") or 0) - (e.get("inicio") or 0)
    if e.get("fase") == "error" or e.get("error"):
        print(f"escaneo fallido: {e.get('error')}", file=sys.stderr)
        return 1
    print(f"escaneo {e.get('fase')}: {e.get('hechos')}/{e.get('total')} elementos en {seg:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
