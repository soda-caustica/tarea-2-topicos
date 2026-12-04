# Nota sobre resultados

El código, los scripts y las plantillas LaTeX están listos para generar todos los
resultados con las trazas MAWI del enunciado. Las trazas y los CSV generados **no**
se incluyen en el repo (son grandes y reproducibles).

## Generar la matriz completa

```bash
python3 run_experiments.py \
  --trace26 traza26.bin --trace25 traza25.bin --trace30 traza30.bin \
  --outdir resultados_act2 --B 4096
```

Recorre `T∈{10,30,60,120}`, `k∈{32,128,512}` y semillas 1..5, y escribe
`resumen_act21.csv` además de los CSV por combinación. Es costoso: con trazas
completas de 15 minutos puede tardar horas.

## Casos puntuales

```bash
./exact_ref traza26.bin 60 > exact_T60.csv
./sketch_intervals traza26.bin 60 128 42 4096 > sk_T60_k128_s42.csv
python3 error_summary.py exact_T60.csv sk_T60_k128_s42.csv

./compare_traces traza25.bin traza26.bin 128 42 4096
./top_contributors traza26.bin traza30.bin 30 > top_contrib.csv
```

Los archivos `.bin` se generan con `pcap2bin` de la Tarea 1 y deben colocarse
como `traza25.bin`, `traza26.bin` y `traza30.bin`, o pasarse con las opciones
`--trace25/--trace26/--trace30`.

Los números de ejemplo obtenidos con una traza local están resumidos en
`conclusiones.md` y en la tabla de `informe.tex`.
