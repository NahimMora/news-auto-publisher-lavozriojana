# HIGH-FINAL · Autopublicador

**[Dictamen y matriz de 34 hallazgos](FINAL-HIGH-REVIEW.md)** · [Repositorio coordinado](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/00-INDEX.md) · [Contrato](contract-v2.json) · [Pruebas](verification.json)

APTO PARA REVISIÓN / NO APTO PARA DESPLIEGUE. Un hallazgo resuelto en el candidato, 25 parciales, seis bloqueados y dos diferidos. La evidencia sintética no acredita resultados en producción.

|Proyecto|Base previa|Tras fetch y pull --ff-only|HEAD técnico probado|main observado|
|---|---|---|---|---|
|[Python](https://github.com/NahimMora/news-auto-publisher-lavozriojana/compare/d6914e12d31ac603e59d595c69eaea5249da159f...d3a717525475615537a7389c749ba43d4382f70e)|[d6914e12d](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/d6914e12d31ac603e59d595c69eaea5249da159f)|[dbf1f8a93](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/dbf1f8a93252a8d387f9da3d53f697ced05528ed)|[d3a717525](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/d3a717525475615537a7389c749ba43d4382f70e)|[4c919af2f](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/4c919af2f098046738b1d11c6e2240d74d525bd6)|
|[Web](https://github.com/NahimMora/lavozriojana-news-app/compare/794300369b46dda75e1eb68759ff024a486a50a5...12c467157176c2bd222484fd303a81ab63577387)|[794300369](https://github.com/NahimMora/lavozriojana-news-app/commit/794300369b46dda75e1eb68759ff024a486a50a5)|[0f0e27147](https://github.com/NahimMora/lavozriojana-news-app/commit/0f0e27147d78b505b13f83ef7f55000205e350dc)|[12c467157](https://github.com/NahimMora/lavozriojana-news-app/commit/12c467157176c2bd222484fd303a81ab63577387)|[73487c5a3](https://github.com/NahimMora/lavozriojana-news-app/commit/73487c5a399dc271e39435732a8eadf7aa356a7e)|

Rama base/refactor-editorial-2026-12-m0. El HEAD técnico es el último cambio de implementación. El commit del índice contiene el cierre documental. La punta se consulta en el historial de la rama.

|Objetivo|Autopublicador|Web|Resultado conjunto|
|---|---|---|---|
|Identidad durable, recuperación y confirmación por lectura|[HF1](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/HF1.md)|[WHF1](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/WHF1.md)|PARCIAL|
|Redacción, privacidad, acceso y runtime|[HF2](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/HF2.md)|[WHF2](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/WHF2.md)|PARCIAL|
|Diseños, narrativa, bloques y revisión de borrador|[HF3](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/HF3.md)|[WHF3](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/WHF3.md)|PARCIAL|
|Valor propio, fechas, fuentes e indexación|[HF4](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/HF4.md)|[WHF4](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/WHF4.md)|PARCIAL|
|Semana privada, consentimiento e interacción|[HF5](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/HF5.md)|[WHF5](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/WHF5.md)|PARCIAL|
|Distribución, versión y restauración|[HF6](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/HF6.md)|[WHF6](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/WHF6.md)|PARCIAL|

## Commits de implementación

- [1b41234](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/1b41234) HF1: Confirmar revisiones por identidad remota
- [2faffc7](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/2faffc7) HF2: Vincular llamadas y proteger rectificaciones
- [189e9bf](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/189e9bf) HF3: Seis composiciones y narración sincronizada en Remotion
- [b8ea5fa](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/b8ea5fa) HF4: Comprobar fuentes, agenda y cobertura editorial
- [ead8ff4](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/ead8ff4) HF5: Verificar semana privada y medición con consentimiento
- [70a8a80](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/70a8a80) HF6: Conciliar destinos y verificar restauración aislada
- [c48aff0](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/c48aff0) HF2: Reutilizar redacción validada y cotejar la reserva al confirmar

- [d3a7175](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/d3a7175) HF6 · Recuperación con procesos independientes

## Muestras

[Comparación gráfica](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/gallery.html) · [Audio y video](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/edicion.mp4) · [Inspección](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/inspection.json) · [Prueba web](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/pages.json) · [Servicio](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/after-agenda-360.jpg) · [Fuentes](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/bodies.json) · [Calendario](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/calendar-counts.json)
