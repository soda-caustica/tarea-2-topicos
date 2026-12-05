#!/usr/bin/env python3
"""Ejecuta las actividades 2.1 y 2.2 sobre las trazas MAWI.

Genera:
  - verificacion.txt, verificacion_cache.txt
  - info_traza{25,26,30}.txt
  - exact_T*.csv y sk_T*_k*_s*.csv para la traza del dia 26
  - resumen_act21.csv y tabla_T*.txt
  - cache_throughput.csv
  - exact/sketch por intervalo y comparaciones completas de los dias 25-26 y 26-30
  - top_*.csv con las IPs que mas contribuyen y su protocolo/puertos
  - resumen_dias.txt y resumen_dias.csv

Ejemplo:
  python3 scripts/run_experiments.py \
    --trace25 traza25.bin --trace26 traza26.bin --trace30 traza30.bin \
    --outdir resultados_act2 --B 4096 --jobs 2
"""
import argparse
import csv
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


def correr(cmd, stdout_path=None, stderr_path=None):
    """Ejecuta un comando, opcionalmente guardando stdout/stderr, y mide el tiempo."""
    print("+", " ".join(str(c) for c in cmd), flush=True)
    t0 = time.perf_counter()
    out = open(stdout_path, "w") if stdout_path else subprocess.DEVNULL
    try:
        p = subprocess.run([str(c) for c in cmd], stdout=out,
                           stderr=subprocess.PIPE, text=True)
    finally:
        if stdout_path:
            out.close()
    dt = time.perf_counter() - t0
    if stderr_path:
        with open(stderr_path, "w") as f:
            f.write(p.stderr)
    if p.returncode != 0:
        sys.stderr.write(p.stderr)
        raise SystemExit("fallo: " + " ".join(str(c) for c in cmd))
    return dt, p.stderr


def leer_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def leer_info(path):
    """Lee la salida de trace_info: total, duracion y filas por T."""
    data = {"total": 0, "duracion": 0.0, "T": {}}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line.startswith("paquetes="):
                data["total"] = int(line.split("=")[1])
            elif line.startswith("duracion_s="):
                data["duracion"] = float(line.split("=")[1])
            elif line and line[0].isdigit():
                p = line.split(",")
                if len(p) == 6 and p[0] != "T":
                    T = int(p[0])
                    data["T"][T] = {
                        "Q": int(p[1]),
                        "comparaciones": int(p[2]),
                        "N1": int(p[3]),
                        "min": int(p[4]),
                        "max": int(p[5]),
                    }
    return data


def percentil(ordenados, p):
    """Percentil con interpolacion lineal (equivale a numpy.percentile)."""
    n = len(ordenados)
    if n == 1:
        return ordenados[0]
    pos = (n - 1) * p
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return ordenados[lo]
    return ordenados[lo] + (ordenados[hi] - ordenados[lo]) * (pos - lo)


def resumen_error(exact_csv, sketch_csv):
    """Error relativo medio/p95 y desviacion de Lhat/Lq contra la referencia."""
    exact = {}
    for r in leer_csv(exact_csv):
        exact[int(r["q"])] = float(r["Lq"])
    errores = []
    coc = []
    for r in leer_csv(sketch_csv):
        q = int(r["q"])
        if q not in exact:
            continue
        L = exact[q]
        if L <= 0:
            continue
        Lh = float(r["Lhat"])
        errores.append(abs(Lh - L) / L)
        coc.append(Lh / L)
    if not errores:
        return 0, 0.0, 0.0, 0.0
    errores.sort()
    n = len(errores)
    media = sum(errores) / n
    p95 = percentil(errores, 0.95)
    mc = sum(coc) / len(coc)
    var = sum((c - mc) ** 2 for c in coc) / len(coc)
    return n, media, p95, math.sqrt(var)


def parse_phi(stderr):
    for line in stderr.splitlines():
        if "phiB=" in line:
            return float(line.split("phiB=")[1].split()[0])
    return float("nan")


def actividad_21(trace26, outdir, Ts, ks, semillas, B, jobs, force):
    print("=== Actividad 2.1: intervalos consecutivos (dia 26) ===", flush=True)
    info_path = os.path.join(outdir, "info_traza26.txt")
    correr(["bin/trace_info", trace26], stdout_path=info_path)
    info = leer_info(info_path)

    exactos = {}
    for T in Ts:
        ex = os.path.join(outdir, f"exact_T{T}.csv")
        if force or not os.path.exists(ex):
            correr(["bin/exact_ref", trace26, str(T)], stdout_path=ex)
        exactos[T] = ex

    tareas = []
    for T in Ts:
        for k in ks:
            for s in semillas:
                sk = os.path.join(outdir, f"sk_T{T}_k{k}_s{s}.csv")
                tareas.append((T, k, s, sk))

    def una(tarea):
        T, k, s, sk = tarea
        if force or not os.path.exists(sk):
            correr(["bin/sketch_intervals", trace26, str(T), str(k), str(s), str(B)],
                   stdout_path=sk)
        return tarea

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futuros = [pool.submit(una, t) for t in tareas]
        for fu in as_completed(futuros):
            fu.result()

    filas = []
    for T in Ts:
        with open(os.path.join(outdir, f"tabla_T{T}.txt"), "w") as tf:
            for k in ks:
                acum = []
                for s in semillas:
                    sk = os.path.join(outdir, f"sk_T{T}_k{k}_s{s}.csv")
                    n, em, ep, sd = resumen_error(exactos[T], sk)
                    teor = math.pi / (2.0 * math.sqrt(k))
                    acum.append((em, ep, sd))
                    tf.write(f"T={T} k={k} s={s} n={n} err_media={em:.6f} "
                             f"p95={ep:.6f} stdLhL={sd:.6f} pi2sqrtk={teor:.6f}\n")
                em_m = sum(x[0] for x in acum) / len(acum)
                ep_m = sum(x[1] for x in acum) / len(acum)
                sd_m = sum(x[2] for x in acum) / len(acum)
                memoria_kb = 2.0 * k * 8.0 / 1024.0
                filas.append((T, k, em_m, ep_m, sd_m,
                              math.pi / (2.0 * math.sqrt(k)), memoria_kb))
        print("hecho T=", T, flush=True)

    with open(os.path.join(outdir, "resumen_act21.csv"), "w") as rf:
        rf.write("T,k,error_medio,p95,std_Lhat_L,pi_2sqrtk,memoria_sketch_kb\n")
        for r in filas:
            rf.write(f"{r[0]},{r[1]},{r[2]:.6f},{r[3]:.6f},{r[4]:.6f},"
                     f"{r[5]:.6f},{r[6]:.3f}\n")

    # Duracion, Q, comparaciones y filas realmente emitidas por el sketch.
    emitidas = {}
    for T in Ts:
        sk = os.path.join(outdir, f"sk_T{T}_k{ks[0]}_s{semillas[0]}.csv")
        with open(sk) as f:
            emitidas[T] = sum(1 for _ in f) - 1  # sin cabecera
        if emitidas[T] != info["T"][T]["comparaciones"]:
            raise SystemExit(
                f"T={T}: se emitieron {emitidas[T]} comparaciones y se esperaban "
                f"{info['T'][T]['comparaciones']} (Q-2)")
    with open(os.path.join(outdir, "intervalos_info.txt"), "w") as f:
        f.write(f"paquetes={info['total']}\nduracion_s={info['duracion']:.3f}\n")
        f.write("T,Q,comparaciones,emitidas,N1\n")
        for T in Ts:
            d = info["T"][T]
            f.write(f"{T},{d['Q']},{d['comparaciones']},{emitidas[T]},{d['N1']}\n")
    # Memoria maxima de la tabla exacta para cada T (IPs destino distintas).
    for T in Ts:
        correr(["bin/distinct_dst", trace26, str(T)],
               stdout_path=os.path.join(outdir, f"distinct26_T{T}.txt"))
    return info


def verificacion_cache(trace26, outdir, info):
    print("=== Verificacion cache vs sin cache (T=10) ===", flush=True)
    N1 = info["T"][10]["N1"]
    maxp = 4 * N1
    con = os.path.join(outdir, "cache_T10.csv")
    sin = os.path.join(outdir, "nocache_T10.csv")
    correr(["bin/sketch_intervals", trace26, "10", "128", "42", "4096", str(maxp), "1"],
           stdout_path=con)
    correr(["bin/sketch_intervals", trace26, "10", "128", "42", "0", str(maxp), "1"],
           stdout_path=sin)
    a = {int(r["q"]): float(r["Lhat"]) for r in leer_csv(con)}
    b = {int(r["q"]): float(r["Lhat"]) for r in leer_csv(sin)}
    peor = 0.0
    qmal = -1
    for q in sorted(set(a) & set(b)):
        d = abs(a[q] - b[q]) / (abs(b[q]) + 1e-12)
        if d > peor:
            peor = d
            qmal = q
    with open(os.path.join(outdir, "verificacion_cache.txt"), "w") as f:
        f.write(f"T=10, k=128, B=4096, max_paquetes={maxp}\n")
        f.write(f"peor_diferencia_relativa={peor:.3e} (q={qmal})\n")
    print(f"cache vs sin cache: peor diff relativa = {peor:.3e}", flush=True)


def cache_throughput(trace26, outdir, info, sigma, B, jobs):
    print("=== Cache y throughput (T=60, k=512) ===", flush=True)
    T, k = 60, 512
    total = info["total"]
    N1 = info["T"][T]["N1"]
    filas = []

    def un_cache(b):
        sk = os.path.join(outdir, f"cacheperf_T60_k512_B{b}.csv")
        err = os.path.join(outdir, f"cacheperf_T60_k512_B{b}.stderr")
        dt, stderr = correr(["bin/sketch_intervals", trace26, str(T), str(k),
                             str(sigma), str(b), "0", "1"], stdout_path=sk, stderr_path=err)
        return b, "traza completa", total, parse_phi(stderr), dt, total / dt

    def sin_cache():
        sk0 = os.path.join(outdir, "cacheperf_T60_k512_B0.csv")
        err0 = os.path.join(outdir, "cacheperf_T60_k512_B0.stderr")
        dt0, stderr0 = correr(["bin/sketch_intervals", trace26, str(T), str(k),
                               str(sigma), "0", str(N1), "1"],
                              stdout_path=sk0, stderr_path=err0)
        return 0, "primer intervalo", N1, parse_phi(stderr0), dt0, N1 / dt0

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futuros = [pool.submit(un_cache, b) for b in [256, 4096, 65536]]
        futuros.append(pool.submit(sin_cache))
        for fu in as_completed(futuros):
            filas.append(fu.result())
    filas.sort(key=lambda r: r[0])
    with open(os.path.join(outdir, "cache_throughput.csv"), "w") as f:
        f.write("B,workload,paquetes,phiB,segundos,paquetes_por_segundo\n")
        for r in filas:
            f.write(f"{r[0]},{r[1]},{r[2]},{r[3]:.4f},{r[4]:.3f},{r[5]:.1f}\n")


def resumen_par(exact_csv, sketch_csv):
    n, em, ep, sd = resumen_error(exact_csv, sketch_csv)
    exact = {int(r["q"]): r for r in leer_csv(exact_csv)}
    sk = {int(r["q"]): r for r in leer_csv(sketch_csv)}
    comunes = sorted(set(exact) & set(sk))
    rerr = []
    for q in comunes:
        r = float(exact[q]["rq"])
        rh = float(sk[q]["rhat"])
        rerr.append(abs(rh - r))
    return n, em, ep, sd, (sum(rerr) / len(rerr) if rerr else 0.0), comunes


def comparar_dias(outdir, trace25, trace26, trace30, B, sigma, jobs):
    print("=== Actividad 2.2: comparacion entre dias ===", flush=True)
    T, k = 60, 512
    exactos = {}
    for nombre, tr in [("25", trace25), ("26", trace26), ("30", trace30)]:
        exactos[nombre] = os.path.join(outdir, f"exact{nombre}_T{T}.csv")
    pares = [("25", "26", trace25, trace26), ("26", "30", trace26, trace30)]

    tareas = []
    tareas.append(("bin/trace_info", [trace25],
                   os.path.join(outdir, "info_traza25.txt"), None))
    tareas.append(("bin/trace_info", [trace30],
                   os.path.join(outdir, "info_traza30.txt"), None))
    tareas.append(("bin/exact_ref", [trace25, str(T)], exactos["25"], None))
    tareas.append(("bin/exact_ref", [trace26, str(T)], exactos["26"], None))
    tareas.append(("bin/exact_ref", [trace30, str(T)], exactos["30"], None))
    tareas.append(("bin/distinct_dst", [trace25, str(T)],
                   os.path.join(outdir, "distinct25_T60.txt"), None))
    tareas.append(("bin/distinct_dst", [trace26, str(T)],
                   os.path.join(outdir, "distinct26_T60.txt"), None))
    tareas.append(("bin/distinct_dst", [trace30, str(T)],
                   os.path.join(outdir, "distinct30_T60.txt"), None))
    for a, b, ta, tb in pares:
        tareas.append(("bin/exact_compare", [ta, tb, str(T)],
                       os.path.join(outdir, f"exact_{a}_{b}_T{T}.csv"), None))
        tareas.append(("bin/compare_intervals",
                       [ta, tb, str(T), str(k), str(sigma), str(B)],
                       os.path.join(outdir, f"sk_{a}_{b}_T{T}_k{k}.csv"), None))
        tareas.append(("bin/compare_traces", [ta, tb, str(k), str(sigma), str(B)],
                       os.path.join(outdir, f"completa_{a}_{b}.csv"),
                       os.path.join(outdir, f"completa_{a}_{b}.txt")))
        tareas.append(("bin/top_contributors", [ta, tb, "20"],
                       os.path.join(outdir, f"top_{a}_{b}.csv"),
                       os.path.join(outdir, f"top_{a}_{b}.txt")))
    tareas.append(("bin/compare_intervals",
                   [trace25, trace26, str(T), str(k), str(sigma), str(B), str(sigma + 1)],
                   os.path.join(outdir, f"sk_25_26_T{T}_k{k}_semillas_distintas.csv"),
                   None))

    def una(t):
        prog, args, salida, err = t
        return correr([prog] + args, stdout_path=salida, stderr_path=err)

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futuros = [pool.submit(una, t) for t in tareas]
        for fu in as_completed(futuros):
            fu.result()

    filas = []
    for a, b, ta, tb in pares:
        ex = os.path.join(outdir, f"exact_{a}_{b}_T{T}.csv")
        sk = os.path.join(outdir, f"sk_{a}_{b}_T{T}_k{k}.csv")
        n, em, ep, sd, rerr, comunes = resumen_par(ex, sk)
        # r entre dias vs r entre minutos consecutivos del dia b.
        rb = {int(r["q"]): float(r["rq"]) for r in leer_csv(exactos[b])}
        rd = {int(r["q"]): float(r["rq"]) for r in leer_csv(ex)}
        comunes_r = sorted(set(rb) & set(rd) & set(comunes))
        r_consec = sum(rb[q] for q in comunes_r) / len(comunes_r) if comunes_r else 0.0
        r_dias = sum(rd[q] for q in comunes_r) / len(comunes_r) if comunes_r else 0.0
        # Lhat frente a |NA-NB|.
        ratios = []
        for r in leer_csv(sk):
            na = int(r["NA"])
            nb = int(r["NB"])
            lh = float(r["Lhat"])
            ratios.append(lh / max(1, abs(na - nb)))
        filas.append({
            "par": f"{a}-{b}", "n": n, "err_medio": em, "p95": ep, "std": sd,
            "rerr": rerr, "r_dias": r_dias, "r_consec_b": r_consec,
            "L_sobre_difN_medio": sum(ratios) / len(ratios) if ratios else 0.0,
            "L_sobre_difN_max": max(ratios) if ratios else 0.0,
        })

    # Semillas distintas por dia (solo 25-26).
    sk_dist = os.path.join(outdir, f"sk_25_26_T{T}_k{k}_semillas_distintas.csv")
    n, em, ep, sd, rerr, comunes = resumen_par(
        os.path.join(outdir, f"exact_25_26_T{T}.csv"), sk_dist)

    completas = {}
    for a, b, ta, tb in pares:
        completas[f"{a}-{b}"] = leer_csv(
            os.path.join(outdir, f"completa_{a}_{b}.csv"))[0]

    tops = {}
    for a, b, ta, tb in pares:
        with open(os.path.join(outdir, f"top_{a}_{b}.txt")) as f:
            lineas = [x.strip() for x in f if x.startswith("NA=")]
        tops[f"{a}-{b}"] = lineas[0] if lineas else ""

    with open(os.path.join(outdir, "resumen_dias.csv"), "w") as f:
        f.write("par,n,error_medio,p95,std_Lhat_L,error_r_medio,"
                "r_dias,r_consecutivo_diaB,L_sobre_difN_medio,L_sobre_difN_max\n")
        for r in filas:
            f.write(f"{r['par']},{r['n']},{r['err_medio']:.6f},{r['p95']:.6f},"
                    f"{r['std']:.6f},{r['rerr']:.6f},{r['r_dias']:.6f},"
                    f"{r['r_consec_b']:.6f},{r['L_sobre_difN_medio']:.3f},"
                    f"{r['L_sobre_difN_max']:.3f}\n")

    with open(os.path.join(outdir, "resumen_dias.txt"), "w") as f:
        f.write("Comparacion por intervalo, T=60 s, k=512\n")
        for r in filas:
            f.write(f"{r['par']}: n={r['n']} err_medio={r['err_medio']:.4f} "
                    f"p95={r['p95']:.4f} std={r['std']:.4f} "
                    f"err_r_medio={r['rerr']:.4f} r_dias={r['r_dias']:.4f} "
                    f"r_consec={r['r_consec_b']:.4f} "
                    f"L/|dN| medio={r['L_sobre_difN_medio']:.2f} "
                    f"max={r['L_sobre_difN_max']:.2f}\n")
        f.write(f"25-26 semillas distintas (sigma={sigma} y {sigma+1}): "
                f"n={n} err_medio={em:.4f} p95={ep:.4f} std={sd:.4f} "
                f"err_r_medio={rerr:.4f}\n")
        f.write("Trazas completas (compare_traces):\n")
        for par, row in completas.items():
            f.write(f"{par}: NA={row['NA']} NB={row['NB']} Lhat={row['Lhat']} "
                    f"|NA-NB|={row['abs_diff_N']} rhat={row['rhat']}\n")
        f.write("Top contribuyentes (referencia exacta):\n")
        for par, linea in tops.items():
            f.write(f"{par}: {linea}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trace25", default="traza25.bin")
    ap.add_argument("--trace26", default="traza26.bin")
    ap.add_argument("--trace30", default="traza30.bin")
    ap.add_argument("--outdir", default="resultados_act2")
    ap.add_argument("--B", default="4096")
    ap.add_argument("--sigma", default="42")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--Ts", default="10,30,60,120")
    ap.add_argument("--ks", default="32,128,512")
    ap.add_argument("--seeds", default="1,2,3,4,5")
    ap.add_argument("--skip-dias", action="store_true")
    ap.add_argument("--skip-cache", action="store_true")
    ap.add_argument("--skip-verif-cache", action="store_true")
    args = ap.parse_args()

    Ts = [int(x) for x in args.Ts.split(",")]
    ks = [int(x) for x in args.ks.split(",")]
    semillas = [int(x) for x in args.seeds.split(",")]
    B = int(args.B)
    sigma = int(args.sigma)

    os.makedirs(args.outdir, exist_ok=True)
    correr(["bin/verify"], stdout_path=os.path.join(args.outdir, "verificacion.txt"))

    info = actividad_21(args.trace26, args.outdir, Ts, ks, semillas, B,
                        args.jobs, args.force)
    if not args.skip_verif_cache:
        verificacion_cache(args.trace26, args.outdir, info)
    if not args.skip_cache:
        cache_throughput(args.trace26, args.outdir, info, sigma, B, args.jobs)
    if not args.skip_dias:
        comparar_dias(args.outdir, args.trace25, args.trace26, args.trace30, B,
                      sigma, args.jobs)
    print("fin", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
