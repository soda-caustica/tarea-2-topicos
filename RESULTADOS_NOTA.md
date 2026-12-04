# Nota sobre resultados (Actividad 2)

## Lo generado en esta ejecucion (ejemplo con `traza.bin` local)

- `resultados_act2_full/exact_T60.csv`: referencia exacta (T=60 s) sobre `traza.bin`.
- `resultados_act2_full/sk_T60_k*_s*.csv`: algunos sketches (T=60) con varias k y semillas (los que alcanzo a generar antes de cortes de tiempo). Se pueden resumir con:

```bash
python3 error_summary.py resultados_act2_full/exact_T60.csv resultados_act2_full/sk_T60_k32_s1.csv
```

## Como generar el resto (script)

```bash
python3 run_all_act2.py --trace26 traza.bin --outdir resultados_act2_full --B 4096
```

Este script recorre `T∈{10,30,60,120}`, `k∈{32,128,512}`, semillas 1..5 y escribe `resumen_act21.csv`.

Para las trazas MAWI del enunciado (días 25/26/30), coloque los archivos `.bin` (generados con `pcap2bin`) como `traza25.bin`, `traza26.bin`, `traza30.bin` en este directorio o pase rutas con `--trace25/--trace26/--trace30`.

## Actividad 2.2 (ejemplo)

```bash
./compare_traces traza.bin traza_ddos.bin 128 42 4096
./top_contributors traza.bin traza_ddos.bin 30 > top_contrib_ejemplo.csv
```
