# Plantilla: Conclusiones (máx. 1 párrafo)

Reemplace los campos entre corchetes con sus resultados:

En esta tarea implementamos el sketch de Cauchy para estimar `||a-b||_1` entre intervalos de
tráfico. Con `T = [valor] s` y `k = [valor]`, el error relativo medio fue `[valor]` (p95
`[valor]`) y la desviación estándar observada de `L̂/L` fue `[valor]`, cercana a
`π/(2√k) = [valor]` (mayor/menor en `[condición]`). El caché con `B = [valor]` redujo las
actualizaciones a `ϕB ≈ [valor]` sin cambiar el resultado (diferencia relativa despreciable).
Comparando días [X] y [Y] con `T = 60 s`, el cambio estimado fue `[L̂ total o resumen]` frente
a un cambio entre minutos consecutivos de `[rango o valor típico]`, mostrando que `[hallazgo
principal: p. ej. el cambio día a día es mayor/menor y se concentra en ciertas IPs/protocolos]`.
En conjunto, el sketch entrega una estimación de `||a-b||_1` con memoria `O(k)` independiente
del número de IPs, a costa de un error aleatorio controlado por `k`.

---

Sugerencia breve (ejemplo de relleno): ajuste números desde `resultados_act2_full/resumen_act21.csv`,
`exacto_T60.csv`, `sketch_*.csv` y `top_contrib_*.csv`.