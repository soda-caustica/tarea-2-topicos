#!/usr/bin/env python3
"""Genera las figuras y tablas LaTeX del informe a partir de resultados_act2.

Uso:
  python3 scripts/graficar.py --outdir resultados_act2 --figdir docs/figuras
"""
import argparse
import csv
import math
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def leer(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def guardar_tabla(path, contenido):
    with open(path, "w") as f:
        f.write(contenido)


def esc(s):
    cambios = {
        "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
        "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(cambios.get(c, c) for c in str(s))


def compactar_proto(s):
    if s == "-":
        return "-"
    partes = []
    for p in s.split("|"):
        if "(" in p:
            nombre = p.split("(")[0]
            n = p.split(":")[-1]
            if float(n) == 0:
                continue
            if float(n) >= 1e6:
                txt = f"{float(n)/1e6:.1f}M"
            elif float(n) >= 1e3:
                txt = f"{float(n)/1e3:.1f}k"
            else:
                txt = n
            partes.append(f"{nombre} {txt}")
    return ", ".join(partes) if partes else "-"


def figura_rq(outdir, figdir, Ts):
    fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.0), sharex=False)
    for ax, T in zip(axes.flat, Ts):
        ex = os.path.join(outdir, f"exact_T{T}.csv")
        sk = os.path.join(outdir, f"sk_T{T}_k128_s1.csv")
        if not (os.path.exists(ex) and os.path.exists(sk)):
            continue
        e = leer(ex)
        # sketch_intervals emite q,NA,NP,Lhat; r_hat se obtiene de Lhat/(NA+NP).
        s = {}
        for r in leer(sk):
            n = int(r["NA"]) + int(r["NP"])
            s[int(r["q"])] = float(r["Lhat"]) / n if n > 0 else 0.0
        q = [int(r["q"]) for r in e]
        re = [float(r["rq"]) for r in e]
        rs = [s.get(x, float("nan")) for x in q]
        ax.plot(q, re, color="black", lw=1.2, label="exacto")
        ax.plot(q, rs, color="#d95f02", lw=1.0, alpha=0.9, label=r"$\hat r_q$")
        ax.set_title(f"T = {T} s")
        ax.set_xlabel("intervalo q")
        ax.set_ylabel(r"$r_q$")
        ax.grid(alpha=0.25)
        ax.set_ylim(0, 1)
    h, l = axes[0, 0].get_legend_handles_labels()
    if h:
        axes[0, 0].legend(loc="best", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(figdir, "fig_rq_T.pdf"))
    plt.close(fig)


def figura_error(outdir, figdir):
    path = os.path.join(outdir, "resumen_act21.csv")
    if not os.path.exists(path):
        return
    filas = leer(path)
    Ts = sorted(set(int(r["T"]) for r in filas))
    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    colores = {10: "#1b9e77", 30: "#d95f02", 60: "#7570b3", 120: "#e7298a"}
    for T in Ts:
        rr = [r for r in filas if int(r["T"]) == T]
        rr.sort(key=lambda r: int(r["k"]))
        ks = [int(r["k"]) for r in rr]
        em = [float(r["error_medio"]) for r in rr]
        ax.plot(ks, em, "o-", color=colores.get(T, None), label=f"T = {T} s")
    rr = sorted(filas, key=lambda r: int(r["k"]))
    teor = {}
    for r in rr:
        teor[int(r["k"])] = float(r["pi_2sqrtk"])
    ks = sorted(teor)
    ax.plot(ks, [teor[k] for k in ks], "k--", label=r"$\pi/(2\sqrt{k})$")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("k")
    ax.set_ylabel("error relativo medio")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(figdir, "fig_error_k.pdf"))
    plt.close(fig)


def figura_dias(outdir, figdir):
    pares = [("25", "26"), ("26", "30")]
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 3.8), sharey=False)
    for ax, (a, b) in zip(axes, pares):
        ex = os.path.join(outdir, f"exact_{a}_{b}_T60.csv")
        sk = os.path.join(outdir, f"sk_{a}_{b}_T60_k512.csv")
        if not (os.path.exists(ex) and os.path.exists(sk)):
            continue
        e = leer(ex)
        s = {int(r["q"]): float(r["Lhat"]) for r in leer(sk)}
        q = [int(r["q"]) for r in e]
        L = [float(r["Lq"]) for r in e]
        Lh = [s.get(x, float("nan")) for x in q]
        ax.plot(q, L, "o-", color="black", ms=3, lw=1.2, label="exacto")
        ax.plot(q, Lh, "s--", color="#d95f02", ms=3, lw=1.0, label=r"$\hat L_q$")
        ax.set_title(f"dias {a} vs {b}")
        ax.set_xlabel("intervalo q (minutos desde el inicio)")
        ax.set_ylabel(r"$\|x_q^{%s}-x_q^{%s}\|_1$" % (a, b))
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(figdir, "fig_dias_L.pdf"))
    plt.close(fig)


def figura_r_dias(outdir, figdir):
    ex1 = os.path.join(outdir, "exact_25_26_T60.csv")
    ex2 = os.path.join(outdir, "exact_26_30_T60.csv")
    ex26 = os.path.join(outdir, "exact26_T60.csv")
    if not (os.path.exists(ex1) and os.path.exists(ex2) and os.path.exists(ex26)):
        return
    d1 = {int(r["q"]): float(r["rq"]) for r in leer(ex1)}
    d2 = {int(r["q"]): float(r["rq"]) for r in leer(ex2)}
    c26 = {int(r["q"]): float(r["rq"]) for r in leer(ex26)}
    qs = sorted(set(d1) & set(d2) & set(c26))
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    ax.plot(qs, [c26[q] for q in qs], "o-", color="#1b9e77", label="26 vs 26 (minutos consecutivos)")
    ax.plot(qs, [d1[q] for q in qs], "s-", color="#7570b3", label="25 vs 26")
    ax.plot(qs, [d2[q] for q in qs], "^-", color="#d95f02", label="26 vs 30")
    ax.set_xlabel("intervalo q")
    ax.set_ylabel(r"$r_q$")
    ax.set_ylim(0, 1)
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(figdir, "fig_r_dias.pdf"))
    plt.close(fig)


def figura_top(outdir, figdir):
    path = os.path.join(outdir, "top_26_30.csv")
    if not os.path.exists(path):
        return
    filas = leer(path)
    filas = filas[:12]
    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    ips = [r["ip"] for r in filas][::-1]
    vals = [float(r["contrib"]) / 1e6 for r in filas][::-1]
    ax.barh(ips, vals, color="#7570b3")
    ax.set_xlabel("contribución a L (millones de paquetes)")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(os.path.join(figdir, "fig_top_26_30.pdf"))
    plt.close(fig)


def leer_distinct(outdir, T):
    """Devuelve (max_ips_distintas, MiB estimados) de distinct26_T*.txt."""
    path = os.path.join(outdir, f"distinct26_T{T}.txt")
    if not os.path.exists(path):
        return None
    with open(path) as f:
        txt = f.read()
    m = re.search(r"max_ips_distintas=(\d+)", txt)
    n = re.search(r"memoria_estimada_MiB=([0-9.]+)", txt)
    if not m or not n:
        return None
    return int(m.group(1)), float(n.group(1))


def tablas(outdir, figdir, B):
    cache_kb = B * 32.0 / 1024.0  # nodo ~16 B + puntero ~8 B + cubetas ~8 B
    act = os.path.join(outdir, "resumen_act21.csv")
    if os.path.exists(act):
        lineas = [
            r"\begin{tabular}{rrrrrrr}",
            r"\toprule",
            r"$T$ (s) & $k$ & error medio & p95 & std$(\hat L/L)$ & $\pi/(2\sqrt{k})$ & mem. total (KiB) \\",
            r"\midrule",
        ]
        for r in leer(act):
            total_kb = float(r["memoria_sketch_kb"]) + cache_kb
            lineas.append(
                f"{r['T']} & {r['k']} & {float(r['error_medio']):.3f} & "
                f"{float(r['p95']):.3f} & {float(r['std_Lhat_L']):.3f} & "
                f"{float(r['pi_2sqrtk']):.3f} & {total_kb:.1f} \\\\")
        lineas += [r"\bottomrule", r"\end{tabular}", ""]
        guardar_tabla(os.path.join(figdir, "tabla_act21.tex"), "\n".join(lineas))

    # Memoria del sketch + cache frente a la tabla hash exacta.
    filas_mem = []
    for T in (10, 30, 60, 120):
        d = leer_distinct(outdir, T)
        if d is None:
            continue
        ips, exact_mib = d
        # El algoritmo mantiene dos sketches activos: 2k valores double.
        sketch_kb = 2.0 * 512 * 8.0 / 1024.0
        total_kb = sketch_kb + cache_kb
        filas_mem.append((T, ips, exact_mib, sketch_kb, cache_kb, total_kb,
                          exact_mib * 1024.0 / total_kb))
    if filas_mem:
        lineas = [
            r"\begin{tabular}{rrrrrrr}",
            r"\toprule",
            r"$T$ (s) & IPs dest. & tabla exacta (MiB) & sketch $2k$ doubles (KiB) & "
            r"cach\'e (KiB) & total (KiB) & raz\'on \\",
            r"\midrule",
        ]
        for T, ips, exact_mib, sk, ck, tot, raz in filas_mem:
            lineas.append(
                f"{T} & {ips:,} & {exact_mib:.1f} & {sk:.1f} & {ck:.1f} & "
                f"{tot:.1f} & {raz:,.0f}$\\times$ \\\\")
        lineas += [r"\bottomrule", r"\end{tabular}", ""]
        guardar_tabla(os.path.join(figdir, "tabla_memoria.tex"),
                      "\n".join(lineas))

    cache = os.path.join(outdir, "cache_throughput.csv")
    if os.path.exists(cache):
        lineas = [
            r"\begin{tabular}{rrrrr}",
            r"\toprule",
            r"$B$ & carga & paquetes & $\phi_B$ & throughput (pkt/s) \\",
            r"\midrule",
        ]
        for r in leer(cache):
            lineas.append(
                f"{r['B']} & {esc(r['workload'])} & {int(r['paquetes']):,} & "
                f"{float(r['phiB']):.3f} & {float(r['paquetes_por_segundo']):,.0f} \\\\")
        lineas += [r"\bottomrule", r"\end{tabular}", ""]
        guardar_tabla(os.path.join(figdir, "tabla_cache.tex"), "\n".join(lineas))

    dias = os.path.join(outdir, "resumen_dias.csv")
    if os.path.exists(dias):
        lineas = [
            r"\begin{tabular}{lrrrrrr}",
            r"\toprule",
            r"par & error medio & p95 & std$(\hat L/L)$ & error de $r$ & $r$ entre d\'ias & $r$ consecutivo \\",
            r"\midrule",
        ]
        for r in leer(dias):
            lineas.append(
                f"{esc(r['par'])} & {float(r['error_medio']):.3f} & "
                f"{float(r['p95']):.3f} & {float(r['std_Lhat_L']):.3f} & "
                f"{float(r['error_r_medio']):.3f} & {float(r['r_dias']):.3f} & "
                f"{float(r['r_consecutivo_diaB']):.3f} \\\\")
        lineas += [r"\bottomrule", r"\end{tabular}", ""]
        guardar_tabla(os.path.join(figdir, "tabla_dias.tex"), "\n".join(lineas))

    info = os.path.join(outdir, "intervalos_info.txt")
    if os.path.exists(info):
        filas = []
        with open(info) as f:
            for line in f:
                p = line.strip().split(",")
                if len(p) == 5 and p[0].isdigit():
                    filas.append(p)
        lineas = [
            r"\begin{tabular}{rrrrr}",
            r"\toprule",
            r"$T$ (s) & $Q$ & $Q-2$ & emitidas & $N_1$ \\",
            r"\midrule",
        ]
        for p in filas:
            lineas.append(
                f"{p[0]} & {p[1]} & {p[2]} & {p[3]} & {int(p[4]):,} \\\\")
        lineas += [r"\bottomrule", r"\end{tabular}", ""]
        guardar_tabla(os.path.join(figdir, "tabla_intervalos.tex"), "\n".join(lineas))

    top = os.path.join(outdir, "top_26_30.csv")
    if os.path.exists(top):
        filas = leer(top)
        lineas = [
            r"\begin{tabular}{@{}lrll@{}}",
            r"\toprule",
            r"IP destino & contribuci\'on & protocolos 26 & protocolos 30 \\",
            r"\midrule",
        ]
        for r in filas[:8]:
            lineas.append(
                f"\\texttt{{{esc(r['ip'])}}} & {int(r['contrib']):,} & "
                f"{esc(compactar_proto(r['protoA']))} & "
                f"{esc(compactar_proto(r['protoB']))} \\\\")
        lineas += [r"\bottomrule", r"\end{tabular}", ""]
        guardar_tabla(os.path.join(figdir, "tabla_top.tex"), "\n".join(lineas))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default="resultados_act2")
    ap.add_argument("--figdir", default="docs/figuras")
    ap.add_argument("--Ts", default="10,30,60,120")
    ap.add_argument("--B", type=int, default=4096)
    args = ap.parse_args()
    Ts = [int(x) for x in args.Ts.split(",")]
    os.makedirs(args.figdir, exist_ok=True)
    figura_rq(args.outdir, args.figdir, Ts)
    figura_error(args.outdir, args.figdir)
    figura_dias(args.outdir, args.figdir)
    figura_r_dias(args.outdir, args.figdir)
    figura_top(args.outdir, args.figdir)
    tablas(args.outdir, args.figdir, args.B)
    print("figuras y tablas en", args.figdir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
