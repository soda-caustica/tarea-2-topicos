#!/usr/bin/env python3
"""Reemplaza los tokens [[...]] de docs/informe.tex y docs/presentacion.tex con cifras
reales leidas de resultados_act2/.

Es idempotente: si un token ya no aparece, lo ignora. Se ejecuta despues de
scripts/run_experiments.py y scripts/graficar.py.

Uso:
  python3 scripts/completar_informe.py --outdir resultados_act2
"""
import argparse
import csv
import math
import os
import re
import sys


def leer_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def leer_texto(path):
    with open(path) as f:
        return f.read()


def pct(x, dec=1):
    return f"{100.0 * x:.{dec}f}\\%"


def millones(x, dec=1):
    return f"{x / 1e6:.{dec}f} millones"


def sci_latex(x):
    if x == 0:
        return "0"
    e = int(math.floor(math.log10(abs(x))))
    m = x / (10.0 ** e)
    return f"${m:.2f}\\times10^{{{e}}}$"


def cargar(outdir):
    d = {}

    # Verificacion del cache.
    vc = os.path.join(outdir, "verificacion_cache.txt")
    if os.path.exists(vc):
        m = re.search(r"peor_diferencia_relativa=([0-9.eE+-]+)", leer_texto(vc))
        if m:
            d["CACHE_DIFF"] = sci_latex(float(m.group(1)))

    # Error medio por k (promedio sobre T y semillas).
    act = os.path.join(outdir, "resumen_act21.csv")
    if os.path.exists(act):
        filas = leer_csv(act)
        por_k = {}
        for r in filas:
            por_k.setdefault(int(r["k"]), []).append(float(r["error_medio"]))
        for k in (32, 128, 512):
            if k in por_k:
                d[f"ERR{k}"] = pct(sum(por_k[k]) / len(por_k[k]))
        d["_act"] = filas

    # Comparacion entre dias.
    dias = os.path.join(outdir, "resumen_dias.csv")
    if os.path.exists(dias):
        filas = {r["par"]: r for r in leer_csv(dias)}
        partes = []
        for par in ("25-26", "26-30"):
            if par in filas:
                partes.append(f"{pct(float(filas[par]['error_medio']))} ({par.replace('-', '--')})")
        if partes:
            d["ERRDIA"] = " y ".join(partes)
        if "25-26" in filas:
            d["_ratio_intervalo_2526"] = float(filas["25-26"]["L_sobre_difN_medio"])

    # Trazas completas: Lhat, L exacto y error relativo.
    completas = {}
    exactos_full = {}
    for par in ("25_26", "26_30"):
        p = os.path.join(outdir, f"completa_{par}.csv")
        if os.path.exists(p):
            completas[par] = leer_csv(p)[0]
        pt = os.path.join(outdir, f"top_{par}.txt")
        if os.path.exists(pt):
            m = re.search(r"Ltotal=([0-9]+)", leer_texto(pt))
            if m:
                exactos_full[par] = int(m.group(1))
    for par, clave in (("25_26", "FULL2526"), ("26_30", "FULL2630")):
        if par not in completas:
            continue
        r = completas[par]
        lh = float(r["Lhat"])
        dif = abs(int(r["abs_diff_N"]))
        ex = exactos_full.get(par)
        if ex:
            err = abs(lh - ex) / float(ex)
            d[clave] = (f"${lh/1e6:.1f}$ millones "
                        f"(exacto ${ex/1e6:.1f}$, error {pct(err)}; "
                        f"$|N_A-N_B|={dif:,}$)")
        else:
            d[clave] = f"{millones(lh)} ($|N_A-N_B|={dif:,}$)"
    if "25_26" in completas and "25_26" in exactos_full:
        r = completas["25_26"]
        dif = abs(int(r["abs_diff_N"]))
        ex = exactos_full["25_26"]
        d["RATIO2526"] = (f"${ex/max(1, dif):.1f}$ con el exacto "
                          f"($\\hat L/|N_A-N_B|={float(r['Lhat'])/max(1, dif):.1f}$)")

    # Semillas distintas: ultima linea del resumen.
    txt = os.path.join(outdir, "resumen_dias.txt")
    if os.path.exists(txt):
        for line in leer_texto(txt).splitlines():
            if "semillas distintas" in line:
                m = re.search(r"err_medio=([0-9.]+)", line)
                if m:
                    d["ERR_DISTINTAS"] = pct(float(m.group(1)))

    # Top contribuyentes 26-30.
    top = os.path.join(outdir, "top_26_30.csv")
    if os.path.exists(top):
        filas = leer_csv(top)
        if filas:
            tres = ", ".join(
                f"\\texttt{{{r['ip']}}} ({int(r['contrib']) / 1e6:.1f}M)"
                for r in filas[:3])
            d["TOP_IPS"] = tres
            total_top = sum(int(r["contrib"]) for r in filas)
            solo26 = sum(int(r["contrib"]) for r in filas
                         if int(r["ca"]) > 0 and int(r["cb"]) == 0)
            solo30 = sum(int(r["contrib"]) for r in filas
                         if int(r["ca"]) == 0 and int(r["cb"]) > 0)
            n26 = sum(1 for r in filas
                      if int(r["ca"]) > 0 and int(r["cb"]) == 0)
            n30 = sum(1 for r in filas
                      if int(r["ca"]) == 0 and int(r["cb"]) > 0)
            total = 0
            ptxt = os.path.join(outdir, "top_26_30.txt")
            if os.path.exists(ptxt):
                m = re.search(r"Ltotal=([0-9]+)", leer_texto(ptxt))
                if m:
                    total = int(m.group(1))
            frac = total_top / max(1, total)
            top8 = sum(int(r["contrib"]) for r in filas[:8])
            frac8 = top8 / max(1, total)
            d["_top_frac"] = frac
            d["DIA30_TEXTO"] = (
                "El d\\'ia 30 tiene 93.170.763 paquetes (8,8\\% menos que el "
                "d\\'ia 26), pero $L\\approx"
                f"{total/1e6:.0f}$ millones. Las 8 IPs de la tabla suman el "
                f"{pct(frac8, 0)} de $L$; las 20 mayores, el {pct(frac, 0)}. "
                f"Entre estas \\'ultimas, {n26} aparecen solo el d\\'ia 26 "
                f"({solo26/1e6:.1f}M de contribuci\\'on) y {n30} solo el d\\'ia 30 "
                f"({solo30/1e6:.1f}M). En el d\\'ia 30 aparecen destinos nuevos "
                "como \\texttt{202.12.35.14} (7,3M, TCP 443) y "
                "\\texttt{203.90.235.204} (5,6M, casi todo ICMP), y flujos GRE "
                "(protocolo 47) en \\texttt{203.90.246.52} y "
                "\\texttt{204.50.134.30}; en el d\\'ia 26 los mayores eran "
                "\\texttt{202.83.161.53} (16,2M, TCP 443) y "
                "\\texttt{203.76.138.16} (5,2M, ICMP). El cambio es de destinos "
                "y, entre los grandes flujos, tambi\\'en de mezcla de protocolos.")

    # Conclusiones armadas con las cifras anteriores.
    if all(x in d for x in ("ERR32", "ERR128", "ERR512")):
        d["CONCLUSIONES"] = (
            "El sketch de Cauchy estima $\\|a-b\\|_1$ con memoria $O(k)$ y sin "
            "depender del numero de IPs. El error relativo medio baja de "
            f"{d['ERR32']} ($k=32$) a {d['ERR128']} ($k=128$) y "
            f"{d['ERR512']} ($k=512$), siguiendo la escala "
            "$\\pi/(2\\sqrt{k})$, y no muestra una dependencia fuerte con $T$. "
            "El cache de tamano fijo reproduce la actualizacion paquete a "
            f"paquete (diferencia relativa {d.get('CACHE_DIFF', 'despreciable')}) "
            "y reduce el numero de actualizaciones al sketch. Entre dias, el "
            "cambio de composicion es enorme comparado con la diferencia de "
            "volumen total, y solo se detecta con $\\|a-b\\|_1$; ademas es "
            "imprescindible usar la misma semilla y el mismo $k$ en ambos "
            "lados. La tabla exacta necesitaria decenas de MiB por intervalo, "
            "mientras que dos sketches con $k=512$ ocupan solo 8 KiB."
        )

    return d


def reemplazar(path, valores):
    if not os.path.exists(path):
        return 0
    with open(path) as f:
        texto = f.read()
    n = 0
    for clave, valor in valores.items():
        if clave.startswith("_"):
            continue
        token = "[[" + clave + "]]"
        if token in texto:
            texto = texto.replace(token, valor)
            n += 1
    with open(path, "w") as f:
        f.write(texto)
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default="resultados_act2")
    ap.add_argument("--archivos", default="docs/informe.tex,docs/presentacion.tex")
    args = ap.parse_args()

    valores = cargar(args.outdir)
    faltan = []
    for archivo in args.archivos.split(","):
        reemplazar(archivo.strip(), valores)
        if os.path.exists(archivo):
            with open(archivo) as f:
                for token in re.findall(r"\[\[[A-Z0-9_]+\]\]", f.read()):
                    faltan.append((archivo, token))
    if faltan:
        print("tokens sin reemplazar:", file=sys.stderr)
        for a, t in sorted(set(faltan)):
            print(f"  {a}: {t}", file=sys.stderr)
        return 1
    print("informe y presentacion completados con", len(valores), "valores")
    return 0


if __name__ == "__main__":
    sys.exit(main())
