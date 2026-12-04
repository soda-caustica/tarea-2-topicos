# Sketch de Cauchy (Tarea 2)

Implementacion simple en C++ del sketch de Cauchy y de la referencia exacta para
estimar cuanto cambia el trafico entre intervalos de tiempo.

## Archivos

- `cauchy.h`, `cauchy.cpp`: mezclador `splitmix64`, generacion determinista de las
  entradas Cauchy `C[j][i]`, y `CauchySketch` (`update`, `reset`, `estimate_l1`).
- `cache.h`, `cache.cpp`: cache fijo de pares (IP, cuenta). Con `B <= 0` se desactiva
  y se actualiza el sketch por cada paquete.
- `exact.h`, `exact.cpp`: distancia L1 exacta entre dos tablas IP -> cuenta.
- `record.h`: registro de 24 bytes que emite `pcap2bin` de la Tarea 1.
- `exact_ref.cpp`: referencia exacta por intervalos (`Nq`, `Lq`, `rq`).
- `sketch_intervals.cpp`: Algoritmo 2 del enunciado (sketch actual/anterior y cache).
- `compare_traces.cpp`: compara dos trazas completas usando la linealidad del sketch.
- `main_verify.cpp`: verificaciones basicas de pesos, sketch y cache.
- `error_summary.py`: resume error relativo medio, percentil 95 y desviacion estandar.
- `reproducir.sh`: compila y corre una demostracion completa.

## Compilacion

```bash
make
```

Requiere `g++` con C++17. No se usan bibliotecas externas.

## Traza

El programa lee archivos binarios generados con `pcap2bin` de la Tarea 1
(registros de 24 bytes, sin cabecera). Por defecto `reproducir.sh` usa `traza.bin`
en este directorio (si existe); si no, intenta `../Tarea_1/trazas/traza.bin`.
Se puede indicar otra ruta con la variable de entorno `TRACE`.

## Uso

```bash
# Referencia exacta cada T segundos: q,Nq,Nprev,Lq,rq
./exact_ref <traza.bin> <T_seg> [max_paquetes]

# Sketch cada T segundos: q,NA,NP,Lhat
# B <= 0 desactiva el cache; el ultimo argumento 1 cierra tambien el ultimo intervalo.
./sketch_intervals <traza.bin> <T_seg> <k> <sigma> <B> [max_paquetes] [cerrar_ultimo]

# Comparacion de dos trazas completas: NA,NB,Lhat,abs_diff_N,rhat
./compare_traces <trazaA.bin> <trazaB.bin> <k> <sigma> <B>

# Verificaciones basicas
./verify
```

Ejemplo:

```bash
./exact_ref traza.bin 60 > exacto.csv
./sketch_intervals traza.bin 60 128 42 4096 > sketch.csv
python3 error_summary.py exacto.csv sketch.csv
```

## Demostracion

```bash
./reproducir.sh
```

Genera la carpeta `resultados/` con la referencia exacta, el sketch para
`T=60 s`, `k=128`, `sigma=42`, la verificacion de cache contra sin cache y una
comparacion entre trazas completas si existe `traza_ddos.bin`. Los tiempos
dependen de la traza; para la traza de 15 minutos de la Tarea 1, el conjunto
toma unos minutos.
