# Sketch de Cauchy (Tarea 2)

Implementación en C++17 del sketch de Cauchy de Indyk para estimar
`||a-b||_1`, la cantidad de tráfico que cambia entre dos intervalos (o entre dos
días), usando memoria independiente del número de IPs. Incluye la referencia
exacta, el experimento completo con las trazas MAWI y la generación de las
figuras/tablas del informe.

## Estructura

- `src/`: código C++17 y cabeceras.
- `scripts/`: scripts Python y `reproducir.sh`.
- `docs/`: informe, presentación, enunciado, notas y `docs/figuras/`.
- `bin/`: ejecutables compilados (ignorado por git).
- `resultados_act2/`: CSV/TXT generados (ignorado por git).

## Requisitos

Versiones usadas para generar los resultados del informe:

- `g++` (GCC) 15.3.1 con C++17; cualquier GCC/Clang reciente con C++17 sirve.
- `python3` 3.14.8 (biblioteca estándar) para `scripts/run_experiments.py` y
  `scripts/error_summary.py`.
- `matplotlib` 3.11.2 para `scripts/graficar.py` (figuras del informe).
- Opcional: `pcap2bin` para convertir los `.pcap.gz`.
- Opcional: `latexmk` 4.88 / `pdflatex` para compilar `docs/informe.tex` y
  `docs/presentacion.tex`.

## Archivos

- `src/cauchy.h`, `src/cauchy.cpp`: `splitmix64`, generación determinista de
  `Entrada(sigma,j,IP)` según el Algoritmo 1 del enunciado y `CauchySketch`
  (`update`, `reset`, `estimate_l1`).
- `src/cache.h`, `src/cache.cpp`: caché de tamaño fijo con pares (IP, cuenta).
  `B <= 0` desactiva el caché.
- `src/exact.h`, `src/exact.cpp`: distancia L1 exacta entre dos tablas IP → cuenta.
- `src/record.h`: registro de 24 bytes que emite `pcap2bin`.
- `src/reference.cpp` (`exact_ref`): referencia exacta por intervalos (`q,Nq,Nprev,Lq,rq`).
- `src/stream_intervals.cpp` (`sketch_intervals`): Algoritmo 2 (sketch actual/anterior
  y caché) para intervalos consecutivos.
- `src/compare.cpp` (`compare_traces`): compara dos trazas completas usando la
  linealidad del sketch.
- `src/compare_intervals.cpp` (`compare_intervals`): compara los intervalos alineados
  de dos trazas (días distintos), con semilla igual o distinta por día.
- `src/exact_compare.cpp` (`exact_compare`): referencia exacta de `||x_A,q - x_B,q||_1`
  para dos trazas alineadas.
- `src/topk_contrib.cpp` (`top_contributors`): IPs destino que más contribuyen a `L`,
  con protocolos y puertos más frecuentes.
- `src/trace_info.cpp` (`trace_info`): duración, paquetes y número de intervalos por `T`.
- `src/distinct_dst.cpp` (`distinct_dst`): IPs destino distintas por intervalo (para
  estimar la memoria de la tabla exacta).
- `src/verify_main.cpp` (`verify`): verificación de pesos, sketch y caché.
- `scripts/error_summary.py`: error relativo medio, percentil 95 y desviación estándar.
- `scripts/run_experiments.py`: ejecuta todas las actividades 2.1 y 2.2 y deja los CSV.
- `scripts/graficar.py`: genera figuras PDF y tablas LaTeX a partir de los resultados.
- `scripts/completar_informe.py`: reemplaza tokens del informe y la presentación.
- `scripts/reproducir.sh`: compila, corre todos los experimentos y genera figuras/tablas.
- `reproducir.sh`: wrapper de raíz que ejecuta `scripts/reproducir.sh`.
- `docs/informe.tex`, `docs/presentacion.tex`: informe y presentación con los resultados.
- `docs/figuras/`: figuras y tablas LaTeX generadas por `graficar.py`.
- `docs/conclusiones.md`, `docs/RESULTADOS_NOTA.md`: resumen de resultados y comandos.
- `docs/Tarea2_2026_TMGVD.pdf`: enunciado de la tarea.

## Compilación

```bash
make
```

Los ejecutables quedan en `bin/`. Para borrarlos:

```bash
make clean
```

## Trazas

Los programas leen archivos binarios generados con `pcap2bin`
(registros de 24 bytes, sin cabecera). Las trazas **no** se incluyen en el repo
por tamaño. Se usan las tres trazas MAWI del enunciado:

| archivo | día | paquetes IPv4 | `.gz` |
|---|---|---|---|
| `201801251400.pcap.gz` | jue 25 ene 2018 | 103.704.262 | 2.25 GB |
| `201801261400.pcap.gz` | vie 26 ene 2018 | 102.202.137 | 2.19 GB |
| `201801301400.pcap.gz` | mar 30 ene 2018 | 93.170.763 | 1.97 GB |

Descargarlas:

```bash
curl -L -C - --retry 20 --retry-delay 5 --retry-all-errors \
  -o 201801251400.pcap.gz "https://mawi.wide.ad.jp/mawi/samplepoint-F/2018/201801251400.pcap.gz"
curl -L -C - --retry 20 --retry-delay 5 --retry-all-errors \
  -o 201801261400.pcap.gz "https://mawi.wide.ad.jp/mawi/samplepoint-F/2018/201801261400.pcap.gz"
curl -L -C - --retry 20 --retry-delay 5 --retry-all-errors \
  -o 201801301400.pcap.gz "https://mawi.wide.ad.jp/mawi/samplepoint-F/2018/201801301400.pcap.gz"
```

Convertirlas con `pcap2bin`:

```bash
zcat 201801251400.pcap.gz | pcap2bin > traza25.bin
zcat 201801261400.pcap.gz | pcap2bin > traza26.bin
zcat 201801301400.pcap.gz | pcap2bin > traza30.bin
```

## Uso

```bash
# Referencia exacta cada T segundos: q,Nq,Nprev,Lq,rq
./bin/exact_ref <traza.bin> <T_seg> [max_paquetes]

# Sketch cada T segundos: q,NA,NP,Lhat
# B <= 0 desactiva el caché; cerrar_ultimo=1 también cierra el último intervalo.
./bin/sketch_intervals <traza.bin> <T_seg> <k> <sigma> <B> [max_paquetes] [cerrar_ultimo]

# Comparación de dos trazas completas: NA,NB,Lhat,|NA-NB|,rhat
./bin/compare_traces <trazaA.bin> <trazaB.bin> <k> <sigma> <B>

# Intervalos alineados de dos trazas: q,NA,NB,Lhat,rhat
./bin/compare_intervals <trazaA.bin> <trazaB.bin> <T_seg> <k> <sigmaA> <B> [sigmaB]

# Referencia exacta por intervalo entre dos trazas: q,NA,NB,Lq,rq
./bin/exact_compare <trazaA.bin> <trazaB.bin> <T_seg>

# Top IPs que más aportan a L, con protocolos y puertos
./bin/top_contributors <trazaA.bin> <trazaB.bin> <topN>

# Información de la traza y memoria de la tabla exacta
./bin/trace_info <traza.bin>
./bin/distinct_dst <traza.bin> <T_seg>

# Verificaciones básicas
./bin/verify
```

Ejemplo:

```bash
./bin/exact_ref traza26.bin 60 > exacto.csv
./bin/sketch_intervals traza26.bin 60 128 42 4096 > sketch.csv
python3 scripts/error_summary.py exacto.csv sketch.csv
```

## Experimentos completos

La forma recomendada es `./reproducir.sh`, que compila, corre todo y genera
las figuras/tablas. Las trazas deben estar en la raíz del repositorio como
`traza25.bin`, `traza26.bin`, `traza30.bin` (o usar `TRACE_DIR`/`TRACE25`/
`TRACE26`/`TRACE30`).

```bash
./reproducir.sh
```

Equivale a:

```bash
python3 scripts/run_experiments.py \
  --trace25 traza25.bin --trace26 traza26.bin --trace30 traza30.bin \
  --outdir resultados_act2 --B 4096 --jobs 2
python3 scripts/graficar.py --outdir resultados_act2 --figdir docs/figuras
```

`scripts/run_experiments.py` recorre:

- Actividad 2.1: `T ∈ {10,30,60,120}` s, `k ∈ {32,128,512}` y semillas
  `σ ∈ {1,2,3,4,5}` sobre el día 26.
- Verificación del caché con `T=10`, `k=128`, `B=4096` contra actualización
  paquete a paquete.
- `ϕ_B` y throughput con `T=60`, `k=512` para
  `B ∈ {256,4096,65536}` y sin caché (sin caché sobre el primer intervalo).
- Actividad 2.2: días 25-26 y 26-30 por intervalo y trazas completas,
  semillas iguales y distintas, y top IPs por contribución con protocolos/puertos.

Las semillas usadas son `σ ∈ {1,2,3,4,5}` en la Actividad 2.1, `σ=42` en la
Actividad 2.2 y `σ=43` para la prueba con semillas distintas por día.

El procesamiento completo es costoso: con las tres trazas de 15 minutos puede
tardar **varias horas**. `--jobs N` permite procesar varios experimentos en
paralelo; el valor razonable depende de los núcleos y de la memoria disponible.
Se pueden correr subconjuntos, por ejemplo:

```bash
python3 scripts/run_experiments.py --outdir resultados_act2 --Ts 60 --ks 128 \
  --seeds 1 --skip-dias --skip-cache
```

## Salidas

Los resultados quedan en `resultados_act2/` (ignorado por git) y las figuras y
tablas LaTeX en `docs/figuras/`. Los archivos principales son:

- `resumen_act21.csv`, `tabla_T*.txt`, `intervalos_info.txt`.
- `verificacion.txt`, `verificacion_cache.txt`, `cache_throughput.csv`.
- `exact_T*.csv`, `sk_T*_k*_s*.csv`.
- `exact_25_26_T60.csv`, `exact_26_30_T60.csv`,
  `sk_*_T60_k512.csv`, `resumen_dias.csv`, `completa_*.csv`.
- `top_25_26.csv`, `top_26_30.csv`.
- `docs/figuras/fig_rq_T.pdf`, `docs/figuras/fig_error_k.pdf`,
  `docs/figuras/fig_dias_L.pdf`, `docs/figuras/fig_r_dias.pdf`,
  `docs/figuras/fig_top_26_30.pdf` y las tablas `docs/figuras/tabla_*.tex`.

Con esos archivos se compilan el informe y la presentación:

```bash
latexmk -cd -pdf docs/informe.tex
latexmk -cd -pdf docs/presentacion.tex
```
