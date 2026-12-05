#!/usr/bin/env python3
"""Resume el error de un CSV de sketch contra uno exacto.

Uso: scripts/error_summary.py exacto.csv sketch.csv
Imprime: comparaciones, error relativo medio, percentil 95 y desv. est. de Lhat/Lq.
"""
import csv
import sys


def leer(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def main():
    if len(sys.argv) != 3:
        print("uso: scripts/error_summary.py exacto.csv sketch.csv", file=sys.stderr)
        return 1
    exacto = {int(r["q"]): float(r["Lq"]) for r in leer(sys.argv[1])}
    sketch = {int(r["q"]): float(r["Lhat"]) for r in leer(sys.argv[2])}

    errores = []
    cocientes = []
    for q in sorted(exacto):
        if q not in sketch:
            continue
        L = exacto[q]
        Lh = sketch[q]
        if L > 0:
            errores.append(abs(Lh - L) / L)
        cocientes.append(Lh / L)

    n = len(errores)
    if n == 0:
        print("sin comparaciones")
        return 1

    errores.sort()
    media = sum(errores) / n
    pos = (n - 1) * 0.95
    lo = int(pos)
    hi = min(n - 1, lo + 1)
    p95 = errores[lo] + (errores[hi] - errores[lo]) * (pos - lo)
    media_coc = sum(cocientes) / len(cocientes)
    var = sum((c - media_coc) ** 2 for c in cocientes) / len(cocientes)
    print(f"comparaciones={n}")
    print(f"error_relativo_medio={media:.6f}")
    print(f"error_relativo_p95={p95:.6f}")
    print(f"std_Lhat_sobre_L={var ** 0.5:.6f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
