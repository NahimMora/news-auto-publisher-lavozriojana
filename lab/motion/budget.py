"""Tope de gasto de IA del laboratorio audiovisual (USD 0,50 en total).

Cada llamada facturable pasa por ``guard(kind)`` ANTES de salir: si el gasto
registrado más el peor caso estimado de esa llamada supera ``SAFE_LIMIT``, se
corta con ``BudgetExceeded`` (no hay reintentos fuera de este control). Después
de la llamada, el gancho sobre ``utils.ai_client._record_instrumentation`` anota
los tokens que informó el SDK y el costo con los precios de lista de
``utils.ai_usage`` (estimación: la factura real está en AI Studio).

El libro queda en ``lab/motion/out/budget.json`` y se acumula entre ejecuciones.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

HARD_LIMIT = 0.50
SAFE_LIMIT = float(os.getenv("MOTION_LAB_SAFE_LIMIT_USD", "0.45"))
LEDGER = Path(__file__).resolve().parent / "out" / "budget.json"

# Peor caso por tipo de llamada (tokens de entrada, tokens de salida, modelo).
WORST = {
    "script": (6000, 1600, "gemini-3.1-flash-lite"),
    "tts": (1500, 90 * 25, "gemini-3.8-flash-tts"),  # 90 s de audio a 25 tokens/s
    "vision": (2500, 300, "gemini-3.1-flash-lite"),
}


class BudgetExceeded(RuntimeError):
    pass


def _load() -> dict:
    if LEDGER.is_file():
        return json.loads(LEDGER.read_text(encoding="utf-8"))
    return {"limit_usd": HARD_LIMIT, "safe_limit_usd": SAFE_LIMIT, "calls": []}


def _save(data: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    tmp = LEDGER.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, LEDGER)


def spent() -> float:
    return round(sum(c.get("usd", 0.0) for c in _load()["calls"]), 6)


def _price(model: str) -> tuple[float, float]:
    from utils.ai_usage import price

    return price(model) or (1.0, 20.0)  # modelo sin precio: el más caro de la lista


def guard(kind: str) -> None:
    tin, tout, model = WORST[kind]
    pin, pout = _price(model)
    worst = tin / 1e6 * pin + tout / 1e6 * pout
    if spent() + worst > SAFE_LIMIT:
        raise BudgetExceeded(f"presupuesto de IA del laboratorio: gastado USD {spent():.4f}, "
                             f"la llamada '{kind}' podría costar USD {worst:.4f} (tope seguro {SAFE_LIMIT})")


def record(*, stage: str, model: str, tokens_in: int, tokens_out: int, success: bool) -> None:
    pin, pout = _price(model)
    usd = tokens_in / 1e6 * pin + tokens_out / 1e6 * pout
    data = _load()
    data["calls"].append({"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "stage": stage, "model": model, "tokens_in": tokens_in,
                          "tokens_out": tokens_out, "usd": round(usd, 6), "success": success,
                          "price_usd_per_m": [pin, pout]})
    data["spent_usd"] = round(sum(c["usd"] for c in data["calls"]), 6)
    _save(data)


def install() -> None:
    """Engancha el registro de uso real y los controles previos a cada llamada."""
    import utils.ai_client as ai
    import utils.nightly_newscast as nn
    import utils.format_reels as fr

    original = ai._record_instrumentation

    def instrumented(**kw):
        meta = kw.get("usage_metadata")
        tin = int(getattr(meta, "prompt_token_count", 0) or 0) or max(1, kw.get("input_chars", 0) // 4)
        tout = int(getattr(meta, "candidates_token_count", 0) or 0) or max(0, kw.get("output_chars", 0) // 4)
        record(stage=str(kw.get("stage") or "?"), model=str(kw.get("model_used") or "?"), tokens_in=tin, tokens_out=tout,
               success=bool(kw.get("success")))
        return original(**kw)

    ai._record_instrumentation = instrumented

    chat = ai.chat_completion

    def guarded_chat(*a, **kw):
        guard("script")
        return chat(*a, **kw)

    ai.chat_completion = guarded_chat

    synth = nn.synthesize

    def guarded_synth(*a, **kw):
        guard("tts")
        kw["retries"] = 1  # sin reintentos facturables fuera del control
        return synth(*a, **kw)

    nn.synthesize = guarded_synth

    check = nn.check_photo

    def guarded_check(*a, **kw):
        guard("vision")
        return check(*a, **kw)

    nn.check_photo = guarded_check

    classify = fr.classify_frames

    def guarded_classify(*a, **kw):
        guard("vision")
        return classify(*a, **kw)

    fr.classify_frames = guarded_classify
