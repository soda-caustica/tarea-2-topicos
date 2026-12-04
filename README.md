# Sketch de Cauchy (Tarea 2)

Implementación simple en C++ del sketch de Cauchy y de la referencia exacta para
estimar cuánto cambia el tráfico (`||a-b||_1`) entre intervalos de tiempo.

## Requisitos

- `g++` con C++17
- `python3` (solo biblioteca estándar para los scripts)
- Opcional: `pcap2bin` de la Tarea 1 para convertir las trazas `.pcap.gz`
- Opcional: LaTeX para compilar `informe.tex` / `presentacion.tex`

## Archivos

- `cauchy.h`, `cauchy.cpp`: mezclador `splitmix64`, generación determinista de las
  entradas Cauchy `C[j][i]`, y `CauchySketch` (`update`, `reset`, `estimate_l1`).
- `cache.h`, `cache.cpp`: caché fijo de pares (IP, cuenta). Con `B <= 0` se desactiva
  y se actualiza el sketch por cada paquete.
- `exact.h`, `exact.cpp`: distancia L1 exacta entre dos tablas IP -> cuenta.
- `record.h`: registro de 24 bytes que emite `pcap2bin` de la Tarea 1.
- `reference.cpp` (binario `exact_ref`): referencia exacta por intervalos (`Nq`, `Lq`, `rq`).
- `stream_intervals.cpp` (binario `sketch_intervals`): Algoritmo 2 del enunciado
  (sketch actual/anterior y caché).
- `compare.cpp` (binario `compare_traces`): compara dos trazas completas usando la
  linealidad del sketch.
- `topk_contrib.cpp` (binario `top_contributors`): IPs destino que más aportan a `L`.
- `verify_main.cpp` (binario `verify`): verificaciones básicas de pesos, sketch y caché.
- `error_summary.py`: resume error relativo medio, percentil 95 y desviación estándar.
- `run_experiments.py`: ejecuta la matriz de experimentos de intervalos y comparación de trazas.
- `reproducir.sh`: compila y corre una demostración.
- `informe.tex`, `presentacion.tex`: plantillas LaTeX.

## Compilación

```bash
make
```

## Trazas

Los programas leen archivos binarios generados con `pcap2bin` de la Tarea 1
(registros de 24 bytes, sin cabecera). Las trazas **no** se incluyen en el repo
por tamaño.

Descargar las trazas MAWI del enunciado (25, 26 y 30 de enero de 2018):

```bash
curl -L -C - --retry 20 --retry-delay 5 --retry-all-errors \
  -o 201801251400.pcap.gz "https://mawi.wide.ad.jp/mawi/samplepoint-F/2018/201801251400.pcap.gz"
curl -L -C - --retry 20 --retry-delay 5 --retry-all-errors \
  -o 201801261400.pcap.gz "https://mawi.wide.ad.jp/mawi/samplepoint-F/2018/201801261400.pcap.gz"
curl -L -C - --retry 20 --retry-delay 5 --retry-all-errors \
  -o 201801301400.pcap.gz "https://mawi.wide.ad.jp/mawi/samplepoint-F/2018/201801301400.pcap.gz"
```

Convertirlas con `pcap2bin` (de la Tarea 1):

```bash
zcat 201801251400.pcap.gz | ../Tarea_1/codigo_entregado/pcap2bin > traza25.bin
zcat 201801261400.pcap.gz | ../Tarea_1/codigo_entregado/pcap2bin > traza26.bin
zcat 201801301400.pcap.gz | ../Tarea_1/codigo_entregado/pcap2bin > traza30.bin
```

También se puede usar cualquier traza local (por ejemplo `traza.bin`).

## Uso

```bash
# Referencia exacta cada T segundos: q,Nq,Nprev,Lq,rq
./exact_ref <traza.bin> <T_seg> [max_paquetes]

# Sketch cada T segundos: q,NA,NP,Lhat
# B <= 0 desactiva el caché; el último argumento 1 cierra también el último intervalo.
./sketch_intervals <traza.bin> <T_seg> <k> <sigma> <B> [max_paquetes] [cerrar_ultimo]

# Comparación de dos trazas completas: NA,NB,Lhat,abs_diff_N,rhat
./compare_traces <trazaA.bin> <trazaB.bin> <k> <sigma> <B>

# Top IPs que más aportan a L entre dos trazas
./top_contributors <trazaA.bin> <trazaB.bin> <topN>

# Verificaciones básicas
./verify
```

Ejemplo:

```bash
./exact_ref traza.bin 60 > exacto.csv
./sketch_intervals traza.bin 60 128 42 4096 > sketch.csv
python3 error_summary.py exacto.csv sketch.csv
```

## Experimentos

### Matriz de intervalos y comparación entre trazas

```bash
python3 run_experiments.py \
  --trace26 traza26.bin --trace25 traza25.bin --trace30 traza30.bin \
  --outdir resultados_act2 --B 4096
```

Esto recorre `T ∈ {10,30,60,120}`, `k ∈ {32,128,512}` y semillas 1..5,
genera CSVs por combinación y `resumen_act21.csv`. Es costoso: con trazas
completas de 15 minutos puede tardar horas.

### Verificación del caché

```bash
./sketch_intervals traza26.bin 10 32 42 4096 9000000 > cache.csv
./sketch_intervals traza26.bin 10 32 42 0    9000000 > nocache.csv
python3 error_summary.py cache.csv nocache.csv
```

### Comparación de días y contribución por IP

```bash
./compare_traces traza25.bin traza26.bin 128 42 4096
./top_contributors traza26.bin traza30.bin 30 > top_contrib.csv
```

### Demostración rápida

```bash
./reproducir.sh
```

Genera `resultados/` con referencia exacta, sketch (`T=60`, `k=128`, `σ=42`),
verificación de caché y comparación de trazas si existe `traza_ddos.bin`.

## Salidas

Los resultados quedan en los CSV que se indiquen (`exact_*.csv`,
`sk_*.csv`, `resumen_act21.csv`, `top_contrib.csv`) y en `resultados_*/`
si se usan los scripts. Con esos archivos se completan las tablas/figuras del
informe (`informe.tex`). Los números de ejemplo y las conclusiones se resumen en
`conclusiones.md`.
