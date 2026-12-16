"""
Vigilancia del token de Meta (Facebook + Instagram).

El 14/12/2026 el token de página venció a las 20:51 (hora AR) y durante dos
días no se publicó nada en Facebook ni en Instagram: la alerta quedó en el
outbox sin webhook configurado y el informe semanal había salido esa misma
mañana. Este módulo revisa el token una vez cada ``META_TOKEN_WATCH_HOURS``
(6 h por defecto) con ``debug_token`` (sólo lectura, token de aplicación) y
manda un correo con el reporte existente (``utils.mailer``) cuando:

- el token es inválido (vencido, revocado, contraseña cambiada), o
- vence en menos de ``META_TOKEN_WARN_DAYS`` días (7 por defecto).

Como máximo un correo cada 24 h por condición. Nunca escribe ni imprime el
token. Un fallo de este chequeo jamás cambia el resultado del ciclo.
"""
from __future__ import annotations

import os
import time

import requests

from utils.file_manager import update_json
from utils.logging_setup import setup_logger
from utils.paths import data_dir

logger = setup_logger("meta_token_watch", "meta_token_watch.log")

TOKEN_VARS = ("FB_PAGE_ACCESS_TOKEN", "IG_ACCESS_TOKEN")
RENEW_HINT = (
    "Para renovarlo: abrir https://developers.facebook.com/tools/explorer/ con la app AutoPublicador_LVR, "
    "generar un token de usuario con los permisos de páginas e Instagram y ejecutar en C:\\LVR:\n"
    "    venv\\Scripts\\python.exe scripts\\renew_meta_token.py\n"
    "El script lo canjea por un token de página que no vence y actualiza el .env (con copia de respaldo)."
)


def state_path() -> str:
    return str(data_dir() / "meta_token_watch.json")


def _graph() -> str:
    return os.getenv("META_GRAPH_API", "https://graph.facebook.com/v19.0").rstrip("/")


def inspect_token(token: str, *, get=requests.get, now: float | None = None) -> dict:
    """Estado de un token según ``debug_token`` con el token de la app.

    Devuelve ``{"valid", "expires_at", "days_left", "type", "error"}``;
    ``expires_at`` 0 significa que no vence."""
    now = now or time.time()
    app_id = os.getenv("FB_APP_ID", "").strip()
    secret = os.getenv("FB_APP_SECRET", "").strip()
    access = f"{app_id}|{secret}" if app_id and secret else token
    response = get(f"{_graph()}/debug_token", params={"input_token": token, "access_token": access}, timeout=20)
    data = (response.json() or {}).get("data") or {}
    expires = int(data.get("expires_at") or 0)
    error = data.get("error") or {}
    return {
        "valid": bool(data.get("is_valid")),
        "expires_at": expires,
        "days_left": None if expires == 0 else round((expires - now) / 86400, 1),
        "type": data.get("type") or "",
        "error": str(error.get("message") or "")[:160],
    }


def evaluate(tokens: dict[str, dict], *, warn_days: float) -> list[dict]:
    """Condiciones a avisar (una por variable)."""
    problems = []
    for name, info in tokens.items():
        if not info.get("valid"):
            problems.append({"key": f"invalid:{name}", "var": name, "kind": "invalid", "detail": info.get("error") or "token inválido"})
        elif info.get("days_left") is not None and info["days_left"] < warn_days:
            problems.append({"key": f"expiring:{name}", "var": name, "kind": "expiring",
                             "detail": f"vence en {info['days_left']} días"})
    return problems


def _message(problems: list[dict]) -> tuple[str, str, str]:
    invalid = any(p["kind"] == "invalid" for p in problems)
    subject = ("URGENTE: el token de Meta no funciona, Facebook e Instagram no publican"
               if invalid else "Aviso: el token de Meta vence pronto")
    lines = [f"- {p['var']}: {p['detail']}" for p in problems]
    text = "\n".join([subject, "", *lines, "", RENEW_HINT])
    html = "<p><b>{}</b></p><ul>{}</ul><pre>{}</pre>".format(
        subject, "".join(f"<li>{p['var']}: {p['detail']}</li>" for p in problems), RENEW_HINT)
    return subject, html, text


def check(*, now: float | None = None, get=requests.get, send=None, force: bool = False) -> dict:
    """Revisa los tokens si corresponde por intervalo y avisa por correo.

    Devuelve un resumen (``skipped``/``problems``/``notified``)."""
    now = now or time.time()
    interval = float(os.getenv("META_TOKEN_WATCH_HOURS", "6")) * 3600
    warn_days = float(os.getenv("META_TOKEN_WARN_DAYS", "7"))
    if os.getenv("META_TOKEN_WATCH_ENABLED", "true").strip().lower() != "true":
        return {"skipped": "disabled"}

    claim: dict = {}

    def reserve(state: dict) -> dict:
        state = state if isinstance(state, dict) else {}
        if not force and now - float(state.get("checked_at") or 0) < interval:
            claim["skip"] = True
            return state
        state["checked_at"] = now
        return state

    state = update_json(state_path(), reserve, {}, expected_type=dict)
    if claim.get("skip"):
        return {"skipped": "interval"}

    tokens: dict[str, dict] = {}
    seen: dict[str, dict] = {}
    for name in TOKEN_VARS:
        value = os.getenv(name, "").strip()
        if not value or value == "PENDIENTE":
            continue
        if value in seen:  # FB e IG suelen compartir el mismo token de página
            tokens[name] = seen[value]
            continue
        try:
            tokens[name] = seen[value] = inspect_token(value, get=get, now=now)
        except Exception as exc:  # noqa: BLE001 — sin red no se concluye nada
            logger.warning("No se pudo revisar %s: %s", name, type(exc).__name__)
    problems = evaluate(tokens, warn_days=warn_days)
    summary = {"checked": {k: {x: v[x] for x in ("valid", "days_left", "type")} for k, v in tokens.items()},
               "problems": [p["key"] for p in problems], "notified": False}
    for name, info in tokens.items():
        logger.info("Token %s: válido=%s vence_en_días=%s tipo=%s", name, info["valid"], info["days_left"], info["type"])
    if not problems:
        update_json(state_path(), lambda s: {**(s or {}), "last_ok_at": now, "notified": {}}, {}, expected_type=dict)
        return summary

    last = (state.get("notified") or {}) if isinstance(state, dict) else {}
    due = [p for p in problems if now - float(last.get(p["key"]) or 0) >= 86400]
    if not due:
        return summary
    if send is None:
        from utils.mailer import send_email as send
    subject, html, text = _message(problems)
    result = send(subject, html, text)
    ok = getattr(getattr(result, "status", None), "value", "") == "success"
    logger.error("Token de Meta con problemas (%s); correo %s", ", ".join(p["key"] for p in problems),
                 "enviado" if ok else f"NO enviado ({getattr(result, 'error_type', '')})")
    if ok:
        def mark(s: dict) -> dict:
            s = s if isinstance(s, dict) else {}
            notified = dict(s.get("notified") or {})
            notified.update({p["key"]: now for p in due})
            s["notified"] = notified
            return s

        update_json(state_path(), mark, {}, expected_type=dict)
    summary["notified"] = ok
    return summary
