#!/usr/bin/env python3
"""Ejecuta parte de la Actividad 2 sobre trazas disponibles.

Ejemplos:
  python3 run_all_act2.py --trace26 ../Tarea_1/trazas/traza.bin --outdir resultados_act2
  python3 run_all_act2.py --trace25 ../Tarea_1/trazas/traza.bin --trace26 ../Tarea_1/trazas/traza_ddos.bin --outdir res_dias
"""
import argparse
import math
import os
import subprocess
import sys


def sh(cmd):
    print("+", " ".join([str(c) for c in cmd]), flush=True)
    subprocess.check_call([str(c) for c in cmd])


def resumen_error(exact_csv, sketch_csv):
    exact = {}
    with open(exact_csv) as f:
        f.readline()
        for line in f:
            p = line.strip().split(",")
            if len(p) < 4:
                continue
            exact[int(p[0])] = float(p[3])
    errores = []
    coc = []
    with open(sketch_csv) as f:
        f.readline()
        for line in f:
            p = line.strip().split(",")
            if len(p) < 4:
                continue
            q = int(p[0])
            if q not in exact:
                continue
            L = exact[q]
            Lh = float(p[3])
            if L <= 0:
                continue
            errores.append(abs(Lh - L) / L)
            coc.append(Lh / L)
    if len(errores) == 0:
        return 0, 0.0, 0.0, 0.0
    errores.sort()
    n = len(errores)
    media = sum(errores) / n
    p95 = errores[min(n - 1, int(math.ceil(0.95 * n)) - 1)]
    mc = sum(coc) / len(coc)
    var = sum((c - mc) ** 2 for c in coc) / len(coc)
    return n, media, p95, math.sqrt(var)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trace26", default="")
    ap.add_argument("--trace25", default="")
    ap.add_argument("--trace30", default="")
    ap.add_argument("--outdir", default="resultados_act2")
    ap.add_argument("--B", default="4096")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)

    if args.trace26 != "":
        print("=== Procesando trace26 ===")
        Ts = [10, 30, 60, 120]
        ks = [32, 128, 512]
        semillas = [1, 2, 3, 4, 5]
        resumen_rows = []
        for T in Ts:
            ex = os.path.join(args.outdir, f"exact_T{T}.csv")
            if not os.path.exists(ex):
                with open(ex, "w") as fout:
                    subprocess.check_call(["./exact_ref", args.trace26, str(T)], stdout=fout)
            with open(os.path.join(args.outdir, f"tabla_T{T}.txt"), "w") as tf:
                for k in ks:
                    errs = []
                    for s in semillas:
                        sk = os.path.join(args.outdir, f"sk_T{T}_k{k}_s{s}.csv")
                        with open(sk, "w") as fout:
                            subprocess.check_call(
                                ["./sketch_intervals", args.trace26, str(T), str(k), str(s), args.B],
                                stdout=fout,
                                stderr=subprocess.DEVNULL,
                            )
                        n, em, ep, sd = resumen_error(ex, sk)
                        teor = math.pi / (2.0 * math.sqrt(k))
                        errs.append((em, ep, sd))
                        tf.write(f"T={T} k={k} s={s} n={n} err_media={em:.6f} p95={ep:.6f} stdLhL={sd:.6f} pi2sqrtk={teor:.6f}\n")
                    # promedio sobre semillas
                    if len(errs) > 0:
                        em_m = sum(e[0] for e in errs) / len(errs)
                        ep_m = sum(e[1] for e in errs) / len(errs)
                        sd_m = sum(e[2] for e in errs) / len(errs)
                        resumen_rows.append((T, k, em_m, ep_m, sd_m, math.pi / (2.0 * math.sqrt(k))))
                tf.flush()
            print("hecho T=", T)
        # tabla resumen CSV
        with open(os.path.join(args.outdir, "resumen_act21.csv"), "w") as rf:
            rf.write("T,k,error_medio,p95,std_Lhat_L,pi_2sqrtk\n")
            for r in resumen_rows:
                rf.write(f"{r[0]},{r[1]},{r[2]:.6f},{r[3]:.6f},{r[4]:.6f},{r[5]:.6f}\n")

    if args.trace25 != "" and args.trace26 != "":
        print("=== Comparacion trace25 vs trace26 (T=60) ===")
        T = 60
        ex25 = os.path.join(args.outdir, "exact25_T60.csv")
        ex26 = os.path.join(args.outdir, "exact26_T60.csv")
        for p, tr in [(ex25, args.trace25), (ex26, args.trace26)]:
            if not os.path.exists(p):
                with open(p, "w") as fout:
                    subprocess.check_call(["./exact_ref", tr, str(T)], stdout=fout)
        sh(["./compare_traces", args.trace25, args.trace26, "128", "42", args.B])
        # top contributors
        tc = os.path.join(args.outdir, "top_contrib_25_26.csv")
        with open(tc, "w") as fout:
            subprocess.check_call(["./top_contributors", args.trace25, args.trace26, "30"], stdout=fout)
        print("top contributors guardado en", tc)

    print("fin")
    return 0


if __name__ == "__main__":
    sys.exit(main())
