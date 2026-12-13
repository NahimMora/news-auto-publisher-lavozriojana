# Cierre editorial · apartado 8 · 13/12/2026

[Apto para revisión. Salida bloqueada](FINAL-EDITORIAL-REVIEW.md) · [Web coordinada](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/editorial-close/WEB-REVIEW.md)

|Pregunta|Evidencia|
|---|---|
|¿Qué instrucciones se modificaron?|[Inventario y líneas de código](PROMPTS-BEFORE-AFTER.md)|
|¿Cómo llegan al artículo, las redes y la placa?|[Recorrido, costos por ruta y flags](FLOW.md) · [Prueba desde el scraper](journey.py) · [Placa renderizada](agenda.png)|
|¿Cómo cambian las piezas?|[29 pares sociales y 6 web con rúbrica](SAMPLES.md) · [30 entradas](corpus.txt)|
|¿Cómo se midió?|[Resultados](RESULTS.json) · [Comparador](compare.py) · [Cálculo](measure.py)|
|¿Qué se aceptaba con la misma respuesta?|[Control](control-probes.json) · [Candidato](candidate-probes.json)|
|¿Cuáles fueron las salidas congeladas?|[Control](control.json) · [Candidato](candidate.json) · [HTML y ancho](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/editorial-close/ssr.json)|

El alcance se limita al nuevo apartado. [Matriz histórica sin cambios](../FINAL-HIGH-REVIEW.md). Base [3718acf](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/3718acfbcc274c7992eb3aed14db2ead38737b33), pull a 20dec8c. Web [c8b4385](https://github.com/NahimMora/lavozriojana-news-app/commit/c8b43854e904aaca0a76de312309b50b6c6315fa), pull a 603bfd8. Ambos avances iniciales solo agregaron las instrucciones. [Núcleo](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/826073f) · [Integración y pruebas](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/0c56e47210ef8f62ee6f132466561b78939fffef) · [Consumo web](https://github.com/NahimMora/lavozriojana-news-app/commit/5ef9ddf9963e342765b9fd0c09917e4f3aec3a56). El commit de estos informes es posterior al código verificado.
