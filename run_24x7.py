"""Supervisor 24x7 con resultados funcionales y heartbeat persistente."""
from __future__ import annotations

import os
import signal
import sys
import threading
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv

load_dotenv()

from utils.alerts import monitor_operational_state
from utils.config import validate_config
from utils.deployment import deployment_plan, stage_environment
from utils.heartbeat import heartbeat_snapshot, write_heartbeat
from utils.logging_setup import setup_logger
from utils.process_runner import run_stage_process
from utils.queue_events import record_queue_event
from utils.stage_result import (
    StageResult,
    StageStatus,
    aggregate_results,
    emit_stage_result,
)

logger = setup_logger("run_24x7", "run_24x7.log")

BASE_DIR = os.path.dirname(__file__)
CYCLE_STEPS = [
    ("run_all.py", None),
    ("editorial_context/refresh_context.py", None),
    ("pipeline/publish_web.py", "web"),
    ("meta/run_fb.py", "facebook"),
    ("meta/run_ig.py", "instagram"),
    # Videos de X del backend HolaSalta: Reel propio, estado propio.
    ("meta/run_x_videos.py", "instagram"),
    # Notas de paparazzi con video: sólo Reel, estado propio.
    ("meta/run_paparazzi_videos.py", "instagram"),
    # Reels propios de Último momento y Datos útiles (después de la web: usan
    # notas ya publicadas). Estado propio; apagados por defecto.
    ("meta/run_format_reels.py", "instagram"),
    # Canal y grupo de WhatsApp: lo que salió en Facebook en este ciclo (y los
    # Reels con nota, como link "VIDEO"). Apagado por defecto.
    ("meta/run_whatsapp.py", "facebook"),
    # Grupos de Facebook por localidad: arma la cola y lanza el publicador
    # aparte (pausas largas sin frenar el ciclo). Apagado por defecto.
    ("meta/run_fb_groups.py", "facebook"),
    # Formatos propios (carrusel de las 8, resumen de los domingos,
    # seguimiento), historias y respuestas: estado y cupos propios, cada uno
    # con su interruptor apagado por defecto. Las historias van después de
    # todo lo que publica en el feed para tomar las publicaciones del ciclo.
    ("meta/run_social_formats.py", "instagram"),
    ("meta/run_stories.py", "instagram"),
    # Historias nativas con stickers reales (instagrapi): después de las de
    # Graph para no duplicar las de último momento. Apagado por defecto.
    ("meta/run_native_stories.py", "instagram"),
    # Historia "Sumate a nuestro WhatsApp" (días fijos a las 20). Apagado por defecto.
    ("meta/run_wa_join_story.py", "instagram"),
    # Historia "Mandanos tu noticia" (video, enlace a wa.me): sólo después de
    # la de "Sumate" del mismo día. Apagado por defecto.
    ("meta/run_wa_aportes_story.py", "instagram"),
    ("meta/run_comment_replies.py", "instagram"),
    ("meta/ig_insights.py", "instagram"),
    # Datos para la web en R2 (lo más visto, servicios, actualizaciones,
    # videos): después de las métricas para tomarlas frescas.
    ("meta/run_web_feed.py", "web"),
    # Borra copias de trabajo viejas (videos bajados, renders, restos de
    # Remotion): el 15/11 el disco llegó a 0,5 GB libres. Apagado por defecto.
    ("pipeline/run_disk_cleanup.py", None),
]
_STEP_TIMEOUTS = {
    "run_all.py": 3600,
    "editorial_context/refresh_context.py": 900,
    "pipeline/publish_web.py": 3600,
    # El default de 600s se quedaba corto: hasta 2 items paparazzi por ciclo,
    # cada uno con video que puede tardar minutos en procesar en Meta, más el
    # reel best-effort y los posts automáticos generales, podían superarlo y
    # perder el ciclo completo (0 procesados) por timeout del subprocess.
    # Con PIPELINE_IG_MAX_PER_CYCLE=12 y algún Reel, 20 min quedaba justo.
    "meta/run_ig.py": 1800,
    # Hasta X_VIDEO_MAX_PER_CYCLE videos: descarga yt-dlp + render + proceso en Meta.
    "meta/run_x_videos.py": 1200,
    # Hasta PAPARAZZI_VIDEO_MAX_PER_CYCLE reels: descarga + render + proceso en Meta.
    "meta/run_paparazzi_videos.py": 1200,
    # El Reel de los domingos renderiza ~30 s de video (hasta 15 min) y el
    # carrusel de la mañana 7 láminas a 2×.
    "meta/run_social_formats.py": 1500,
    "meta/run_stories.py": 900,
    "meta/run_native_stories.py": 900,
    # Render de 11 s de video (hasta 10 min) + subida.
    "meta/run_wa_aportes_story.py": 900,
    # Hasta un Reel de cada formato por ciclo: guion + voz + render (~1-2 min c/u).
    "meta/run_format_reels.py": 1500,
}
_DEFAULT_STEP_TIMEOUT = 600

_running = True


def _handle_sigterm(sig, frame) -> None:
    global _running
    logger.info("Señal de apagado recibida; se finalizará de forma controlada")
    _running = False


signal.signal(signal.SIGTERM, _handle_sigterm)
if hasattr(signal, "SIGINT"):
    signal.signal(signal.SIGINT, _handle_sigterm)


def run_step(
    script: str,
    *,
    heartbeat_callback=None,
    heartbeat_interval: float = 30.0,
    extra_env: dict[str, str] | None = None,
) -> StageResult:
    timeout = _STEP_TIMEOUTS.get(script, _DEFAULT_STEP_TIMEOUT)
    stop_heartbeat = threading.Event()
    worker: threading.Thread | None = None
    if heartbeat_callback:
        def pulse() -> None:
            while not stop_heartbeat.wait(max(1.0, heartbeat_interval)):
                try:
                    heartbeat_callback()
                except Exception:
                    logger.exception("No se pudo actualizar heartbeat durante %s", script)

        worker = threading.Thread(target=pulse, daemon=True)
        worker.start()

    try:
        result = run_stage_process(
            script,
            base_dir=BASE_DIR,
            timeout=timeout,
            extra_env=extra_env,
        )
    finally:
        stop_heartbeat.set()
        if worker:
            worker.join(timeout=2)

    logger.info(
        "Etapa %s status=%s exit=%s %s/%s",
        script,
        result.status.value,
        result.exit_code,
        result.succeeded,
        result.selected,
    )
    return result


def run_cycle(cycle_number: int, *, heartbeat_interval: float = 30.0) -> StageResult:
    started_wall = time.time()
    started_mono = time.monotonic()
    results: list[StageResult] = []
    plan = deployment_plan()

    def pulse() -> None:
        write_heartbeat(
            cycle_number=cycle_number,
            supervisor_status="running",
            cycle_started_at=started_wall,
            cycle_finished_at=None,
            stage_results=results,
        )

    logger.info("")
    logger.info("=" * 60)
    logger.info("CICLO #%s - %s", cycle_number, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    logger.info("=" * 60)
    pulse()

    for script, channel in CYCLE_STEPS:
        if channel and not plan.channel_enabled(channel):
            result = StageResult(
                stage=channel,
                status=StageStatus.NO_WORK,
                details={
                    "disabled": True,
                    "deployment_mode": plan.mode.value,
                    "kill_switch": plan.kill_switches[channel],
                },
            )
            results.append(result)
            pulse()
            continue
        result = run_step(
            script,
            heartbeat_callback=pulse,
            heartbeat_interval=heartbeat_interval,
            extra_env=stage_environment(channel, plan) if channel else None,
        )
        results.append(result)
        pulse()

    aggregate = aggregate_results(
        f"cycle_{cycle_number}",
        results,
        duration_seconds=time.monotonic() - started_mono,
    )
    finished = time.time()
    write_heartbeat(
        cycle_number=cycle_number,
        supervisor_status="waiting",
        cycle_started_at=started_wall,
        cycle_finished_at=finished,
        stage_results=results,
    )
    try:
        alert_result = monitor_operational_state()
        if alert_result.status == StageStatus.DEGRADED:
            logger.warning("Entrega de alertas degradada: %s", alert_result.error_type)
    except Exception:
        # El canal de alertas nunca debe bloquear ni falsear el resultado del pipeline.
        logger.exception("Falló el motor de alertas; el ciclo conserva su resultado")
    try:
        # Token de Meta: aviso por correo si venció o vence pronto (cada 6 h).
        from utils.meta_token_watch import check as check_meta_token

        if plan.channel_enabled("facebook") or plan.channel_enabled("instagram"):
            check_meta_token()
    except Exception:
        logger.exception("Falló la revisión del token de Meta; el ciclo conserva su resultado")
    logger.info(
        "Ciclo #%s status=%s etapas aceptables=%s/%s",
        cycle_number,
        aggregate.status.value,
        sum(1 for result in results if result.acceptable),
        len(results),
    )
    return aggregate


def _initial_cycle_number() -> int:
    snapshot = heartbeat_snapshot()
    data = snapshot.get("data") or {}
    try:
        return int(data.get("cycle_number") or 0)
    except (TypeError, ValueError):
        return 0


def main() -> StageResult:
    global _running
    report = validate_config(scope="supervisor")
    if not report.ok:
        result = StageResult(
            stage="supervisor",
            status=StageStatus.FAILED,
            failed=len(report.errors),
            error_type="configuration_error",
            details={"config": report.to_dict()},
        )
        logger.error("Supervisor no iniciado por configuración inválida: %s", report.to_dict())
        return result

    interval = int(os.getenv("PIPELINE_24X7_INTERVAL_SECONDS", "3600"))
    heartbeat_interval = int(os.getenv("PIPELINE_24X7_HEARTBEAT_SECONDS", "30"))
    plan = deployment_plan()
    cycle_number = _initial_cycle_number()
    cycle_results: list[StageResult] = []
    previous = (heartbeat_snapshot().get("data") or {}).get("deployment") or {}
    previous_mode = str(previous.get("deployment_mode") or "")
    if previous_mode != plan.mode.value:
        record_queue_event(
            stage="deployment",
            status="changed",
            reason="deployment_mode_changed",
            metadata={"from": previous_mode or None, "to": plan.mode.value},
        )
    logger.info(
        "=== Supervisor 24x7 iniciado; intervalo=%ss modo=%s canales=%s ===",
        interval,
        plan.mode.value,
        sorted(plan.enabled_channels),
    )

    while _running:
        cycle_number += 1
        result = run_cycle(cycle_number, heartbeat_interval=heartbeat_interval)
        cycle_results.append(result)
        if not _running:
            break

        elapsed = 0
        while elapsed < interval and _running:
            wait_for = min(heartbeat_interval, interval - elapsed)
            time.sleep(wait_for)
            elapsed += wait_for
            write_heartbeat(
                cycle_number=cycle_number,
                supervisor_status="waiting",
                cycle_started_at=None,
                cycle_finished_at=time.time(),
                stage_results=(result.details.get("children") or []),
            )

    write_heartbeat(
        cycle_number=cycle_number,
        supervisor_status="stopped",
        cycle_started_at=None,
        cycle_finished_at=time.time(),
        stage_results=[],
    )
    logger.info("=== Supervisor 24x7 detenido ===")
    if not cycle_results:
        return StageResult("supervisor", StageStatus.NO_WORK)
    return aggregate_results("supervisor", cycle_results)


if __name__ == "__main__":
    raise SystemExit(emit_stage_result(main()))
