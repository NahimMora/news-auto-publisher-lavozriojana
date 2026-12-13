"""Ficha privada v1 derivada. La evidencia conserva posiciones del texto fuente."""
import hashlib
import json
import re
import unicodedata
from utils.editorial_priority import normalize_category


def identity(item):
    key = item.get("canonical_url") or item.get("url") or item.get("meta_queue_key")
    if not key:
        key = json.dumps([item.get("titulo_original") or item.get("titulo"), item.get("fecha")])
    return hashlib.sha256(str(key).encode()).hexdigest()


def excerpt(paragraphs):
    """Cubrir el cierre y una posible fe de erratas con el mismo límite."""
    text = " ".join(str(p) for p in paragraphs)
    if len(text) <= 1500:
        return text
    markers = list(re.finditer(r"\b(?:rectific\w*|aclaraci[oó]n|desment\w*|suspend\w*|cancel\w*)", text, re.I))
    if markers and 820 < markers[-1].start() < len(text) - 660:
        location = markers[-1].start()
        return text[:800] + " […] " + text[location-100:location+250] + " […] " + text[-330:]
    return text[:950] + " […] " + text[-540:]


def supported_tag(tag, source, allowed):
    """Conservar solo topónimos explícitos, sin deducir la sede por el gentilicio."""
    if not tag or tag not in allowed:
        return ""
    words = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", tag[1:])
    if words in ("Chamical Rioja", "Anguinan Rioja"):
        words = words.removesuffix(" Rioja")
    if tag in {"#AndalgalaRioja", "#SerroNegro", "#AmingoCiudad", "#GeneralAngel"}:
        return ""
    def fold(value):
        return unicodedata.normalize("NFKD", value).encode("ascii","ignore").decode().casefold()
    return tag if re.search(r"\b"+re.escape(fold(words))+r"\b",fold(source)) else ""


def review(source, output):
    """Alertas conservadoras. Una coincidencia textual no certifica el hecho."""
    from openIA.caption_generator import invented_riojan_reference
    from pipeline.node_webapp.editorial import _extract_numbers
    warnings = []
    if invented_riojan_reference(source, output):
        warnings.append("unsupported_place")
    if _extract_numbers(output, include_uno=False) - _extract_numbers(source):
        warnings.append("unsupported_number")
    if re.search(r"\b(?:suspend\w*|cancel(?:ad\w*|aron|ó|a|an))\b",source,re.I) and not re.search(
            r"\b(?:suspend\w*|cancel(?:ad\w*|aron|ó|a|an))\b",output,re.I):
        warnings.append("missing_correction")
    if re.search(r"\bsin imputación\b",source,re.I) and re.search(r"\b(?:conden\w*|culpable|imputad\w*)\b",output,re.I):
        warnings.append("judicial_escalation")
    if re.search(r"\b(?:sin sede confirmada|no está confirmada)\b",source,re.I) and not re.search(
            r"\b(?:sin|no|inciert\w*|pendiente)\b",output,re.I):
        warnings.append("uncertainty_lost")
    for marker, code in [(r"\bno se\b", "negation"), (r"\bsegún\b", "attribution"),
                         (r"\bpresunt\w*\b", "presumption"), (r"\bpodría\b", "possibility")]:
        if re.search(marker,source,re.I) and not re.search(marker,output,re.I):
            warnings.append(code + "_lost")
    for quote in re.findall(r'«([^»]+)»',output):
        if quote not in source:
            warnings.append("quote_not_literal")
    before = set(re.findall(r"\b\d+(?:[,.]\d+)?\s*(?:km|kg|mm|%|pesos|horas)\b",source,re.I))
    after = set(re.findall(r"\b\d+(?:[,.]\d+)?\s*(?:km|kg|mm|%|pesos|horas)\b",output,re.I))
    if after - before:
        warnings.append("unsupported_unit")
    return warnings


def derive(original, result):
    from openIA.caption_generator import _riojan_terms
    paragraphs = original.get("parrafos") or []
    references = [{"index": i, "sha256": hashlib.sha256(text.encode()).hexdigest(),
                   "mentions": sorted(_riojan_terms(text)), "status": "reported"}
                  for i, text in enumerate(paragraphs) if isinstance(text, str) and text.strip()]
    category = normalize_category(result.get("seccion") or "sociedad")
    source = (str(original.get("titulo") or "")+" "+" ".join(str(t) for t in paragraphs)).strip()
    flags = review(source, str(result.get("titulo") or "")) if result.get("titulo") else ["no_title"]
    return {"schema": "card.1", "articleId": identity(original),
            "revisionDigest": hashlib.sha256(source.encode()).hexdigest(), "legacyCategory": category,
            "topic": None if category == "interior" else category,
            "scope": None, "places": [], "evidence": references,
            "baseTitle": result.get("titulo"), "update": bool(original.get("event_update")),
            "uncertainty": ["mentions_only",*flags],
            "eligibility": {k: "hold" if flags else "review" for k in ("web","ig","fb","wa")}}
