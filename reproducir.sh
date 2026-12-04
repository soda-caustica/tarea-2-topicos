#!/usr/bin/env bash
# Ejecuta una demostracion de los experimentos sobre una traza binaria de pcap2bin.
# La ruta se puede cambiar con:  TRACE=/ruta/traza.bin ./reproducir.sh
# Los tiempos de ejecucion son aproximados y dependen del computador.
set -e

cd "$(dirname "$0")"
TRACE="${TRACE:-traza.bin}"
if [ ! -f "$TRACE" ]; then
    TRACE="../Tarea_1/trazas/traza.bin"
fi
OUT=resultados
mkdir -p "$OUT"

echo "== compilando =="
make

echo "== verificaciones del sketch y del cache =="
./verify | tee "$OUT/verificacion.txt"

# Referencia exacta con intervalos de 60 s.
echo "== referencia exacta (T=60) =="
./exact_ref "$TRACE" 60 > "$OUT/exacto_T60.csv"
cat "$OUT/exacto_T60.csv"

# Sketch de Cauchy con cache. Se puede repetir con mas k y semillas.
echo "== sketch (T=60, k=128, sigma=42, B=4096) =="
./sketch_intervals "$TRACE" 60 128 42 4096 > "$OUT/sketch_T60_k128_s42.csv"
python3 error_summary.py "$OUT/exacto_T60.csv" "$OUT/sketch_T60_k128_s42.csv" \
    | tee "$OUT/resumen_T60_k128_s42.txt"

# Verificacion del cache: mismo Lhat con cache y sin cache, T=10, primeros 9M paquetes.
echo "== verificacion cache vs sin cache (T=10, k=32, 9M paquetes) =="
./sketch_intervals "$TRACE" 10 32 42 4096 9000000 > "$OUT/cache_T10.csv" 2> "$OUT/cache_T10.stats"
./sketch_intervals "$TRACE" 10 32 42 0 9000000 > "$OUT/nocache_T10.csv" 2> "$OUT/nocache_T10.stats"
python3 error_summary.py "$OUT/cache_T10.csv" "$OUT/nocache_T10.csv" \
    | tee "$OUT/resumen_cache_vs_nocache.txt"

# Comparacion entre dos trazas completas (si existe la traza con ataque).
OTRA="${OTRA:-../Tarea_1/trazas/traza_ddos.bin}"
if [ -f "$OTRA" ]; then
    echo "== comparacion entre trazas completas =="
    ./compare_traces "$TRACE" "$OTRA" 128 42 4096 \
        | tee "$OUT/comparacion_trazas.csv"
fi

echo "== listo: resultados en $OUT/ =="
