#!/usr/bin/env python3
"""Actividad 2.1: intervalos consecutivos.

Ejecuta referencia exacta y sketch para T in {10,30,60,120}, k in {32,128,512}
y 5 semillas. Guarda CSVs y resumenes en un directorio de salida.

Uso:
  python3 run_act2_1.py <traza.bin> <directorio_salida> [B_cache]
"""
import math
import os
import subprocess
import sys


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.check_call(cmd)


def mediana(lista):
    xs = sorted(lista)
    n = len(xs)
    return xs[n // 2]


def resumen_error(exact_csv, sketch_csv):
    exact = {}
    with open(exact_csv) as f:
        head = f.readline()
        for line in f:
            parts = line.strip().split(",")
            if len(parts) < 4:
                continue
            q = int(parts[0])
            L = float(parts[3])
            exact[q] = L

    errores = []
    cocientes = []
    with open(sketch_csv) as f:
        head = f.readline()
        for line in f:
            parts = line.strip().split(",")
            if len(parts) < 4:
                continue
            q = int(parts[0])
            Lh = float(parts[3])
            if q not in exact:
                continue
            L = exact[q]
            if L <= 0:
                continue
            errores.append(abs(Lh - L) / L)
            cocientes.append(Lh / L)

    n = len(errores)
    if n == 0:
        return 0, 0.0, 0.0, 0.0
    errores.sort()
    media = sum(errores) / n
    p95 = errores[min(n - 1, int(math.ceil(0.95 * n)) - 1)]
    mc = sum(cocientes) / len(cocientes)
    var = sum((c - mc) ** 2 for c in cocientes) / len(cocientes)
    return n, media, p95, math.sqrt(var)


def main():
    if len(sys.argv) < 3:
        print("uso: run_act2_1.py <traza.bin> <salida> [B]", file=sys.stderr)
        return 1
    traza = sys.argv[1]
    salida = sys.argv[2]
    B = sys.argv[3] if len(sys.argv) > 3 else "4096"
    os.makedirs(salida, exist_ok=True)

    Ts = [10, 30, 60, 120]
    ks = [32, 128, 512]
    semillas = [1, 2, 3, 4, 5]

    # Genera referencias exactas (una por T).
    for T in Ts:
        ex = os.path.join(salida, f"exact_T{T}.csv")
        if os.path.exists(ex):
            continue
        run(["./exact_ref", traza, str(T), "0"], )
        # redirige via shell seria mejor; aqui lo hacemos simple:
    # (para simplicidad, el usuario puede correr exact_ref antes; o ajustamos)

    print("Listo el esqueleto. Ajustar llamadas a subprocess con stdout.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
