#!/usr/bin/env bash
# Reproduce todos los experimentos del informe y genera las figuras/tablas.
#
# Requisitos:
#   - g++ con C++17
#   - python3 con matplotlib (para las figuras)
#   - latexmk/pdflatex (opcional, solo para compilar el informe)
#   - las trazas MAWI convertidas con pcap2bin en la raíz del repositorio:
#       traza25.bin, traza26.bin, traza30.bin
#     (o indicar otro directorio/archivos con TRACE_DIR/TRACE25/TRACE26/TRACE30)
#
# El procesamiento completo es costoso: con las tres trazas de 15 minutos y
# cientos de millones de paquetes puede tardar varias horas. JOBS controla
# cuántos procesos se ejecutan en paralelo (por defecto 2).
set -e

cd "$(dirname "$0")/.."

TRACE_DIR="${TRACE_DIR:-.}"
TRACE25="${TRACE25:-$TRACE_DIR/traza25.bin}"
TRACE26="${TRACE26:-$TRACE_DIR/traza26.bin}"
TRACE30="${TRACE30:-$TRACE_DIR/traza30.bin}"
OUTDIR="${OUTDIR:-resultados_act2}"
FIGDIR="${FIGDIR:-docs/figuras}"
JOBS="${JOBS:-2}"

for f in "$TRACE25" "$TRACE26" "$TRACE30"; do
    if [ ! -f "$f" ]; then
        echo "Falta la traza: $f" >&2
        echo "Convierta las trazas MAWI con pcap2bin (ver README.md)." >&2
        exit 1
    fi
done

echo "== compilando =="
make

echo "== verificaciones del sketch y del cache =="
mkdir -p "$OUTDIR"
./bin/verify | tee "$OUTDIR/verificacion.txt"

echo "== experimentos (esto puede tardar horas) =="
python3 scripts/run_experiments.py \
    --trace25 "$TRACE25" --trace26 "$TRACE26" --trace30 "$TRACE30" \
    --outdir "$OUTDIR" --B 4096 --jobs "$JOBS" --force

echo "== figuras y tablas LaTeX =="
python3 scripts/graficar.py --outdir "$OUTDIR" --figdir "$FIGDIR"

if command -v latexmk >/dev/null 2>&1; then
    echo "== compilando informe y presentacion =="
    latexmk -cd -pdf -interaction=nonstopmode docs/informe.tex
    latexmk -cd -pdf -interaction=nonstopmode docs/presentacion.tex
fi

echo "== listo: resultados en $OUTDIR, figuras/tablas en $FIGDIR =="
