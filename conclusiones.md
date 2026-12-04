# Conclusiones

## Resultados de ejemplo (traza local, T=60 s, B=4096)

Con `traza.bin` local (Tarea 1), usando el sketch de Cauchy con caché `B=4096` y `T=60 s`:

- Para `k=32` (5 semillas), el error relativo medio del estimador de `||a-b||_1` fue aproximadamente
  0.205–0.267 (p95 ~0.46–0.80), y la desviación estándar observada de `L̂/L` estuvo en ~0.19–0.30,
  del orden de `π/(2√k)≈0.278`.
- Para `k=128` (5 semillas), el error relativo medio fue aproximadamente 0.084–0.102 (p95 ~0.177–0.326),
  con desviación estándar de `L̂/L` ~0.095–0.136, cercana a `π/(2√k)≈0.139`.
- En verificaciones, el caché produjo el mismo resultado que sin caché (diferencia relativa despreciable)
  y redujo las actualizaciones (`ϕB` reportado por el programa en corridas previas ≈0.39 en ese flujo).

En términos cualitativos, `||a-b||_1` captura el cambio total de cuentas por IP destino entre intervalos;
comparar solo `|N_a-N_b|` puede ocultar redistribuciones (mismo total, distinta composición). El sketch
permite estimar ese cambio con memoria `O(k)` independiente del número de IPs distintas, con error
controlado al aumentar `k` (consistente con la escala `1/√k`).

## Plantilla para las trazas MAWI (completar)

En esta tarea implementamos el sketch de Cauchy para estimar `||a-b||_1` entre intervalos de
tráfico. Con `T = [valor] s` y `k = [valor]`, el error relativo medio fue `[valor]` (p95
`[valor]`) y la desviación estándar observada de `L̂/L` fue `[valor]`, cercana a
`π/(2√k) = [valor]`. El caché con `B = [valor]` redujo las actualizaciones a `ϕB ≈ [valor]`
sin cambiar el resultado. Comparando días [X] y [Y] con `T = 60 s`, el cambio estimado fue
`[L̂ total]` frente a un cambio entre minutos consecutivos de `[rango típico]`, mostrando que
`[hallazgo principal]`. En conjunto, el sketch entrega una estimación de `||a-b||_1` con memoria
`O(k)` independiente del número de IPs, a costa de un error aleatorio controlado por `k`.

> Nota: los números de la primera sección son de la traza de ejemplo `traza.bin`. Para el informe
> final use las trazas MAWI (días 25/26/30) y los CSV generados por `run_experiments.py`.
