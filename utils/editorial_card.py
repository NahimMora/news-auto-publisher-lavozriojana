"""Ficha privada v1 derivada. La evidencia conserva posiciones del texto fuente."""
import hashlib
import json
from utils.editorial_priority import normalize_category


def identity(item):
    key = item.get("canonical_url") or item.get("url") or item.get("meta_queue_key")
    if not key:
        key = json.dumps([item.get("titulo_original") or item.get("titulo"), item.get("fecha")])
    return hashlib.sha256(str(key).encode()).hexdigest()


def derive(original, result):
    from openIA.caption_generator import _riojan_terms
    paragraphs = original.get("parrafos") or []
    references = [{"index": i, "sha256": hashlib.sha256(text.encode()).hexdigest(),
                   "mentions": sorted(_riojan_terms(text)), "status": "reported"}
                  for i, text in enumerate(paragraphs) if isinstance(text, str) and text.strip()]
    category = normalize_category(result.get("seccion") or "sociedad")
    return {"schema": "card.1", "articleId": identity(original), "legacyCategory": category,
            "topic": None if category == "interior" else category,
            "scope": None, "places": [], "evidence": references,
            "baseTitle": result.get("titulo"), "update": bool(original.get("event_update")),
            "uncertainty": ["mentions_only"], "eligibility": {}}
