# Puntos de inferencia y configuración explícita

Complementa el análisis de prompts en 01-HIGH-REPORT. Incluye SDK, alias y configuraciones, no contar filas como llamadas. Parámetros ausentes heredan los del cliente o del proveedor.

|Ubicación|Invocación|Argumentos|
|---|---|---|
|openIA/caption_generator.py:197|chat_completion|model=model temperature=0.6 max_tokens=700 timeout=timeout json_mode=True|
|openIA/caption_generator.py:568|chat_completion|model=model temperature=0.4 max_tokens=240 if include_highlight else 200 timeout=timeout json_mode=True|
|openIA/premium_package_generator.py:442|chat_completion|model=model temperature=0.4 max_tokens=2600 timeout=timeout json_mode=True|
|openIA/reel_generator.py:126|chat_completion|model=model temperature=0.7 max_tokens=400 timeout=float(os.getenv('GEMINI_TIMEOUT', '60'))|
|openIA/rewrite_news.py:189|chat_completion|model=GEMINI_MODEL temperature=0.7 max_tokens=200 timeout=GEMINI_TIMEOUT|
|pipeline/node_webapp/editorial.py:1147|chat_completion|model=model temperature=0.55 if feedback else 0.35 max_tokens=1800 timeout=timeout json_mode=True stage='editorial_enricher'|
|utils/ai_client.py:122|types.GenerateContentConfig|temperature=temperature max_output_tokens=max_tokens response_mime_type='application/json' if json_mode else 'text/plain'|
|utils/ai_client.py:130|client.models.generate_content|model=model_used|
|utils/classifier.py:86|chat_completion|model=model temperature=0 max_tokens=15 timeout=timeout|
|utils/comment_replies.py:125|completion|temperature=0.2 max_tokens=300 json_mode=True stage='comment_reply'|
|utils/judicial_sources.py:103|chat_completion|model=os.getenv('GEMINI_MODEL', 'gemini-3.1-flash-lite') temperature=0 max_tokens=60 timeout=float(os.getenv('GEMINI_TIMEOUT', '30')) json_mode=True|
|utils/newscast_v3.py:746|client.models.generate_content|model=os.getenv('NIGHTLY_NEWSCAST_VISION_MODEL') or os.getenv('GEMINI_MODEL'|
|utils/newscast_v3.py:481|completion|model=model temperature=0.4 if attempt == 1 else 0.55 max_tokens=6000 timeout=float(os.getenv('GEMINI_TIMEOUT', '90')) json_mode=True stage='nightly_newscast'|
|utils/newscast_v3.py:749|types.GenerateContentConfig|response_mime_type='application/json' temperature=0|
|utils/nightly_newscast.py:551|types.GenerateContentConfig|response_modalities=['AUDIO']|
|utils/nightly_newscast.py:680|client.models.generate_content|model=os.getenv('NIGHTLY_NEWSCAST_VISION_MODEL') or os.getenv('GEMINI_MODEL'|
|utils/nightly_newscast.py:474|completion|model=model temperature=0.4 if attempt == 1 else 0.55 max_tokens=3000 timeout=float(os.getenv('GEMINI_TIMEOUT', '90')) json_mode=True stage='nightly_newscast'|
|utils/nightly_newscast.py:558|client.models.generate_content|model=model|
|utils/nightly_newscast.py:683|types.GenerateContentConfig|response_mime_type='application/json' temperature=0|
|utils/ops_report.py:340|completion|temperature=0.3 max_tokens=600 stage='ops_report'|
|utils/paparazzi_relevance.py:103|chat_completion|model=model temperature=0 max_tokens=10 timeout=timeout|
|utils/preflight.py:310|client.models.generate_content|model=str(env.get('GEMINI_MODEL', 'gemini-3.1-flash-lite'))|
|utils/reel_editorial_score.py:118|chat_completion|model=model temperature=0.2 max_tokens=200 timeout=timeout json_mode=True|
|utils/same_event.py:192|completion|model=os.getenv('GEMINI_MODEL', 'gemini-3.1-flash-lite') temperature=0 max_tokens=120 timeout=float(os.getenv('GEMINI_TIMEOUT', '30')) json_mode=True|
