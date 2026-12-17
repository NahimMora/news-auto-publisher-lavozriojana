# Rendimiento: ANTES (FormatReel de producción) vs DESPUÉS (motion-lab/4)

Equipo: Intel64 Family 6 Model 165 Stepping 3, GenuineIntel · 12 hilos · 32 GB · Windows-10-10.0.26300-SP0.
Render ANTES: concurrencia por defecto de Remotion (mitad de los núcleos); DESPUÉS: concurrencia 4, GL angle.
Memoria y CPU: muestreo del árbol de procesos cada 0,25 s (aproximado). Sin IA: voz y guion de la caché.

## Promedio de los casos

| Métrica | ANTES | DESPUÉS | Cambio |
|---|---:|---:|---:|
| Tiempo de render (s) | 36,6 | 48,4 | +32 % |
| Render ÷ duración (veces tiempo real) | 1,78 | 2,34 | +31 % |
| Memoria pico (MB) | 3.790 | 7.030 | +85 % |
| CPU total (s) | 174 | 251 | +44 % |
| Núcleos promedio | 4,76 | 5,13 | +8 % |
| Duración (s) | 20,9 | 20,9 | +0 % |
| Peso (MB) | 7,89 | 30,45 | +286 % |
| Bitrate (kbps) | 3.188 | 11.952 | +275 % |
| Cambios de plano por minuto | 21,5 | 35,7 | +66 % |
| Segundos por plano | 2,65 | 1,64 | -38 % |
| Movimiento (dif. media de luz por cuadro) | 1,56 | 5,46 | +250 % |
| Cuadros casi quietos (%) | 66,8 | 6,5 | -90 % |
| Tiempo congelado (s) | 3,67 | 0,00 | -100 % |
| Saturación media | 14,4 | 13,7 | -5 % |
| Loudness (LUFS) | -18,5 | -14,7 | — |
| Pico real (dBFS) | -1,4 | -1,7 | — |

## Por caso

| Caso | Sección | Render A/D (s) | Memoria A/D (MB) | Peso A/D (MB) | Cortes/min A/D | Movimiento A/D | Quietos % A/D | LUFS A/D |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Cuotas de colegios privados llegan a 500 mil pesos e | educacion | 39,6 / 50,7 | 3.660 / 6.994 | 7,93 / 33,08 | 15,9 / 34,4 | 2,06 / 5,60 | 65,6 / 4,6 | -19,4 / -14,5 |
| Nuevos centros de transferencia de residuos en la Ca | sociedad | 37,0 / 50,5 | 3.588 / 6.355 | 7,20 / 34,07 | 16,3 / 21,6 | 1,79 / 2,92 | 70,1 / 4,8 | -17,8 / -14,6 |
| Canasta básica: una familia necesitó $1.658.000 para | economia | 42,7 / 56,1 | 3.588 / 6.782 | 9,85 / 39,66 | 13,8 / 32,2 | 1,82 / 6,04 | 58,9 / 2,2 | -17,5 / -14,7 |
| Controlan incendio en complejo de departamentos | policiales | 30,3 / 39,3 | 4.001 / 7.209 | 6,75 / 20,37 | 26,8 / 42,0 | 1,31 / 6,19 | 65,6 / 10,0 | -19,2 / -15,1 |
| Alerta amarilla por tormentas y mosquitos: recomenda | sociedad | 38,2 / 53,4 | 3.978 / 7.651 | 9,62 / 38,89 | 26,4 / 39,5 | 1,11 / 6,11 | 71,5 / 4,6 | -17,6 / -14,6 |
| Incendio en una vivienda de Tuizón: no hubo heridos | policiales | 31,8 / 40,4 | 3.927 / 7.188 | 5,97 / 16,66 | 29,9 / 44,7 | 1,26 / 5,90 | 69,2 / 12,7 | -19,5 / -14,6 |

Estas cifras miden el render y el ritmo visual, no la retención: el efecto en la audiencia
sólo se sabrá publicando y midiendo. Estado: pendiente de aprobación visual del responsable.
