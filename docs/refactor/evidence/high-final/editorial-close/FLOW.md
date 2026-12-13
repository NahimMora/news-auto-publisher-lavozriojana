# Recorrido del apartado 8

## Selección y orden

1. Desde [scraping/runner.py L23](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/0c56e47210ef8f62ee6f132466561b78939fffef/scraping/runner.py#L23) se conserva staging separado, la cola durable, bloqueos, antigüedad, alertas meteorológicas con ruta propia, duplicados y gate judicial. same_event indeterminado retiene antes del redactor. El cupo de farándula se comprueba antes de gastar si su filtro está habilitado.
2. [openIA/rewrite_news.py L355](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/0c56e47210ef8f62ee6f132466561b78939fffef/openIA/rewrite_news.py#L355) combina cuando está habilitado. Alternativa separada para respuesta mal formada y clasificación heredada. La ficha privada voz.2.1 identifica el artículo, revisión, huella original y fragmentos indexados. Una fiscalía que investiga en Chilecito conserva Policiales e interior. El medio no prueba localía. El extractor es deliberadamente conservador con homónimos, sedes y lugares no reconocidos. No existe un dato de impacto local verificable para cada noticia. Se evita completar ese campo por inferencia.
3. [openIA/rewrite_news.py L831](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/0c56e47210ef8f62ee6f132466561b78939fffef/openIA/rewrite_news.py#L831) aplica decisiones de fallback y router. Las colas Meta y web llevan la ficha y la misma revisión. Web conserva el título de origen. Se preservan los arreglos vacíos y la marca caption_deferred en la normalización. El journal omite material pesado. Investigaciones con editorialV1 quedan fuera de la transferencia social. Sin contrato adecuado el emisor las bloquea. No hay migración de datos anteriores.
4. [pipeline/node_webapp/editorial.py L1413](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/0c56e47210ef8f62ee6f132466561b78939fffef/pipeline/node_webapp/editorial.py#L1413) usa el contexto seleccionado. Se admite corroboración oficial coincidente con el original y antecedente verificado con fecha, fuente, relación y límites. El archivo propio no autoriza un nuevo hecho. El ejercicio con teatro distingue el acta de 2024 del anuncio actual. Si falta respaldo externo habrá que aportarlo y verificarlo antes de utilizarlo. El ejemplo de investigación es privado y requiere voto de la revisión exacta.
5. [pipeline/node_webapp/publisher.py L204](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/0c56e47210ef8f62ee6f132466561b78939fffef/pipeline/node_webapp/publisher.py#L204) preserva guide y editorialV1 para el sobre v2. El transporte proyecta únicamente bloques admitidos. [pipeline/node_webapp/publisher.py L665](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/0c56e47210ef8f62ee6f132466561b78939fffef/pipeline/node_webapp/publisher.py#L665) verifica identidad y revisión y no pega una confirmación en una ficha distinta. Los borradores o resultados ambiguos siguen retenidos. Para la ruta candidata coordinada se requiere v2 en ambos lados. No mezclar un emisor v0 con este flujo.
6. [utils/social_caption.py L145](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/0c56e47210ef8f62ee6f132466561b78939fffef/utils/social_caption.py#L145) revalida el snapshot. Instagram complementa la placa. Facebook conserva URL y evita repetir el título cuando coincide con el arranque. [utils/whatsapp_feed.py L162](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/0c56e47210ef8f62ee6f132466561b78939fffef/utils/whatsapp_feed.py#L162) usa el título y el dato accionable sin hashtags, respetando alertas del canal y grupo. Las colas, clientes, frecuencias y permisos de entrega permanecen separados. La [placa](agenda.png) surge de [utils/visual_v2_props.py L183](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/0c56e47210ef8f62ee6f132466561b78939fffef/utils/visual_v2_props.py#L183) y el selector existente. No se pasó un plan gráfico a la entrada.

## Llamadas observadas en el recorrido aislado

|Caso|Llamadas simuladas de contenido y decisión|
|---|---|
|Entrada válida de servicio|Una combinada, una web, cero adicionales al reusar en IG, FB y WhatsApp. Contexto real del motor con fragmento oficial sintético.|
|Sin web|Una de caption al pedirlo. Al repetir la misma entrada se reutiliza el resultado.|
|Video|Combinada y caption anticipado, sin exigir paso por la web.|
|Cambio de revisión|Nueva combinada y nuevo caption. Los timestamps operativos solos no invalidan web.|
|same_event no disponible|Cero llamadas de redacción. Se ejercitó el reintento acotado de la cola.|
|Vencida|Cero, se conserva la expiración.|
|JSON combinado inválido|Una combinada, una separada, clasificación simulada. No equivale a un único turno de IA.|
|Proveedor inválido|Un intento en la prueba de titulares, sin iniciar una cascada.|
|Sin derechos|La ruta v3 rechaza el recurso. La placa sin foto usa evidencia textual.|
|Investigación|Seis pares SSR incluyen un borrador oculto antes de preview, voto obsoleto rechazado y aprobación sintética exacta.|

## Configuración, sin inferir el estado en memoria

|Variable|Código o muestra|Perfil de arranque versionado|Ensayo|
|---|---|---|---|
|EDITORIAL_INTENT_V2|false|Sin asignación directa|true en candidato|
|REWRITE_SINGLE_CALL_ENABLED|false|Sin asignación directa|true|
|CAPTION_LAZY_ENABLED|false|Sin asignación directa|true en comparación. La ficha difiere estáticos por defecto|
|IG_CAPTION_FROM_WEB_ENABLED|false|true|true|
|LOCALITY_DECK_LAZY_ENABLED|false|true|La ficha usa extracción propia|
|SAME_EVENT_CHECK_ENABLED|false|true|true en recorrido|
|EDITORIAL_ROUTER_ENABLED|false|Sin asignación directa|true en recorrido|
|EDITORIAL_TITLE_GUARD|false|Sin asignación directa|El candidato valida aun sin guard legacy|
|VISUAL_STYLE_VERSION|v1 de referencia|v2|Composición v2 directa con EDITORIAL_DESIGN_V3=true|
|EDITORIAL_DESIGN_V3, IMPORT_V2_ENABLED, WEB_EDITORIAL_CACHE_V3|false|Sin asignación directa|true|
|WEB_EDITORIAL_RETRIES_V2|false|Sin asignación directa|Sin cambio|
|EDITORIAL_ENRICHER_MAX_REVISIONS|1 en código, 5 en ejemplo|No inferir|1 en comparación|
|EDITORIAL_BLOCKS_ENABLED en Next|false|Hosting desconocido|true en SSR|

[Perfil](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/0c56e47210ef8f62ee6f132466561b78939fffef/scripts/start_24x7_production.ps1) y [ejemplo](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/0c56e47210ef8f62ee6f132466561b78939fffef/.env.example). Los valores activos en procesos, sus overrides y el hosting siguen sin verificar. Sin lectura de secretos ni modificación del perfil.
