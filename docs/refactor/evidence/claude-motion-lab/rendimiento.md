# Rendimiento: ANTES (FormatReel de producción) vs DESPUÉS (motion-lab/4)

Equipo: Intel64 Family 6 Model 165 Stepping 3, GenuineIntel · 12 hilos · 32 GB · Windows-10-10.0.26300-SP0.
Render ANTES: concurrencia por defecto de Remotion (mitad de los núcleos); DESPUÉS: concurrencia 4, GL angle.
Memoria y CPU: muestreo del árbol de procesos cada 0,25 s (aproximado). Sin IA: voz y guion de la caché.

## Promedio de los casos

| Métrica | ANTES | DESPUÉS | Cambio |
|---|---:|---:|---:|
| Tiempo de render (s) | 36,6 | 47,7 | +30 % |
| Render ÷ duración (veces tiempo real) | 1,79 | 2,32 | +30 % |
| Memoria pico (MB) | 3.602 | 6.875 | +91 % |
| CPU total (s) | 175 | 245 | +40 % |
| Núcleos promedio | 4,79 | 5,09 | +6 % |
| Duración (s) | 20,6 | 20,7 | +0 % |
| Peso (MB) | 7,99 | 28,81 | +261 % |
| Bitrate (kbps) | 3.280 | 11.575 | +253 % |
| Cambios de plano por minuto | 22,6 | 29,4 | +30 % |
| Segundos por plano | 2,48 | 2,06 | -17 % |
| Movimiento (dif. media de luz por cuadro) | 1,57 | 4,79 | +205 % |
| Cuadros casi quietos (%) | 64,7 | 6,6 | -90 % |
| Tiempo congelado (s) | 3,68 | 0,00 | -100 % |
| Saturación media | 14,6 | 14,1 | -4 % |
| Loudness (LUFS) | -17,7 | -14,6 | — |
| Pico real (dBFS) | -1,4 | -2,5 | — |

## Por caso

| Caso | Sección | Render A/D (s) | Memoria A/D (MB) | Peso A/D (MB) | Cortes/min A/D | Movimiento A/D | Quietos % A/D | LUFS A/D |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Colonias de verano: horarios y costos en la ciudad | sociedad | 38,6 / 48,1 | 3.787 / 6.643 | 9,11 / 37,83 | 17,3 / 14,4 | 1,93 / 4,64 | 54,5 / 3,5 | -16,1 / -14,5 |
| Coordinan acciones preventivas contra el dengue ante | salud | 37,4 / 49,4 | 3.252 / 6.413 | 6,44 / 30,17 | 16,2 / 16,0 | 1,61 / 2,58 | 72,9 / 2,6 | -17,1 / -14,8 |
| Cuotas de colegios privados llegan a 500 mil pesos e | educacion | 39,5 / 52,5 | 3.809 / 6.995 | 7,93 / 33,08 | 15,9 / 34,4 | 2,06 / 5,60 | 65,6 / 4,6 | -19,4 / -14,5 |
| Calendario escolar 2027: inicio de clases y fechas c | educacion | 34,4 / 44,7 | 3.173 / 7.144 | 7,44 / 23,50 | 19,0 / 37,8 | 2,40 / 4,56 | 62,6 / 4,6 | -17,4 / -14,2 |
| El Parque Acuático suma el kamikaze y prepara su cua | sociedad | 35,1 / 45,4 | 3.836 / 6.382 | 8,15 / 36,89 | 28,4 / 21,9 | 2,23 / 3,99 | 50,4 / 3,3 | -17,8 / -14,3 |
| Nuevos centros de transferencia de residuos en la Ca | sociedad | 37,5 / 50,2 | 3.187 / 6.313 | 7,20 / 34,08 | 16,3 / 21,6 | 1,79 / 2,92 | 70,1 / 4,7 | -17,8 / -14,6 |
| Canasta básica: una familia necesitó $1.658.000 para | economia | 43,4 / 56,5 | 3.199 / 6.715 | 9,85 / 39,67 | 13,8 / 32,1 | 1,82 / 6,04 | 58,9 / 2,2 | -17,5 / -14,3 |
| Claudio Saúl fue reelecto presidente del Tribunal Su | politica | 39,1 / 54,8 | 3.855 / 6.459 | 8,31 / 33,28 | 24,0 / 14,4 | 1,01 / 2,75 | 75,5 / 8,2 | -19,5 / -16,1 |
| Controlan incendio en complejo de departamentos | policiales | 29,9 / 39,6 | 4.101 / 7.244 | 6,61 / 20,45 | 26,8 / 42,0 | 1,30 / 6,17 | 66,2 / 10,3 | -19,2 / -15,1 |
| Detuvieron a un joven que intentó romper la ventana  | policiales | 34,2 / 44,8 | 4.014 / 7.121 | 6,63 / 20,93 | 25,2 / 31,4 | 1,24 / 6,97 | 68,4 / 6,7 | -16,6 / -14,5 |
| Alerta amarilla por tormentas y mosquitos: recomenda | sociedad | 42,3 / 53,9 | 3.779 / 7.484 | 9,54 / 38,64 | 26,4 / 36,7 | 1,13 / 5,93 | 70,9 / 4,6 | -17,6 / -14,4 |
| Ulapes cuenta con un nuevo campamento vial | interior | 32,9 / 43,1 | 3.519 / 6.963 | 8,62 / 24,64 | 20,3 / 33,6 | 1,73 / 4,43 | 37,7 / 5,3 | -16,5 / -14,1 |
| Reconstruyen el esqueleto del "abuelo de los dinosau | cultura | 35,8 / 44,8 | 3.490 / 6.735 | 9,60 / 22,55 | 23,9 / 35,7 | 1,12 / 4,74 | 69,8 / 12,5 | -18,0 / -14,7 |
| Reparan sistemas de agua potable en el interior tras | interior | 38,3 / 54,0 | 3.549 / 7.520 | 8,37 / 29,80 | 29,7 / 29,5 | 1,26 / 4,92 | 71,8 / 5,0 | -17,7 / -14,3 |
| Choque en Ruta 5: tres heridos tras impacto entre ca | policiales | 36,0 / 41,8 | 3.541 / 6.393 | 8,05 / 18,79 | 27,8 / 24,7 | 1,22 / 4,49 | 69,8 / 15,5 | -15,8 / -14,6 |
| Incendio en una vivienda de Tuizón: no hubo heridos | policiales | 30,8 / 40,0 | 3.541 / 7.477 | 5,97 / 16,65 | 29,9 / 44,7 | 1,26 / 5,87 | 69,4 / 12,7 | -19,5 / -14,6 |

Estas cifras miden el render y el ritmo visual, no la retención: el efecto en la audiencia
sólo se sabrá publicando y midiendo. Estado: pendiente de aprobación visual del responsable.
