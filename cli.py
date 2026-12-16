"""CLI segura de operación y diagnóstico del AutoPublicador La Voz Riojana."""
from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv

# Las rutas y varios clientes se fijan al importar sus módulos. El entorno debe
# estar cargado antes de cualquier import de ``utils`` para que .env sea efectivo.
load_dotenv()

from utils.config import diagnose_environment, validate_config
from utils.alerts import alert_test, monitor_operational_state
from utils.canary import run_canary
from utils.deployment import deployment_plan, stage_environment
from utils.heartbeat import collect_queue_metrics, heartbeat_snapshot
from utils.file_manager import JsonStateError, backup_json, restore_json
from utils.facebook_reconcile import (
    apply_facebook_decisions,
    build_facebook_report,
)
from utils.paths import ROOT_DIR, data_dir, logs_dir
from utils.preflight import PREFLIGHT_SCOPES, run_preflight
from utils.process_runner import run_stage_process
from utils.queue_cutover import (
    apply_cutover,
    apply_latest_window,
    apply_social_reset,
    build_cutover_report,
    build_latest_window_report,
    build_social_reset_report,
)
from utils.stage_result import StageResult, StageStatus, aggregate_results
from utils.editorial_router import report_routing
from utils.media_library import cleanup_expired_assets, search_library


BASE_DIR = str(ROOT_DIR)
PYTHON = sys.executable

LOG_FILES = {
    "supervisor": "run_24x7.log",
    "scraper": "run_all.log",
    "rewrite": "rewrite_news.log",
    "classifier": "classifier.log",
    "web": "publish_web.log",
    "facebook": "run_fb.log",
    "instagram": "run_ig.log",
    "fb_client": "fb_client.log",
    "ig_client": "ig_client.log",
    "r2": "r2_storage.log",
}

CYCLE_SCRIPTS = [
    ("run_all.py", 3600, None),
    ("pipeline/publish_web.py", 3600, "web"),
    ("meta/run_fb.py", 600, "facebook"),
    ("meta/run_ig.py", 600, "instagram"),
    ("meta/ig_insights.py", 600, "instagram"),
]


def _pid_file() -> Path:
    return data_dir() / ".supervisor.pid"


def _read_pid() -> int | None:
    try:
        with _pid_file().open("r", encoding="ascii") as handle:
            return int(handle.read().strip())
    except (FileNotFoundError, OSError, ValueError):
        return None


def _write_pid(pid: int) -> None:
    path = _pid_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".supervisor.pid.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="ascii") as handle:
            handle.write(str(int(pid)))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass


def _clear_pid() -> None:
    try:
        _pid_file().unlink()
    except FileNotFoundError:
        pass


def _is_running(pid: int) -> bool:
    try:
        import psutil

        process = psutil.Process(pid)
        command = " ".join(process.cmdline()).lower()
        return process.is_running() and "run_24x7.py" in command
    except Exception:
        # No se usa os.kill(pid, 0): podría aceptar un PID reutilizado por otro proceso.
        return False


def _psutil_available() -> bool:
    try:
        import psutil  # noqa: F401
    except ImportError:
        return False
    return True


def _tail(path: Path, count: int = 30) -> list[str]:
    try:
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            lines = handle.readlines()
        return [line.rstrip() for line in lines[-count:]]
    except FileNotFoundError:
        return []


def _color(text: str, code: str) -> str:
    return f"\033[{code}m{text}\033[0m"


def green(text: str) -> str:
    return _color(text, "32")


def red(text: str) -> str:
    return _color(text, "31")


def yellow(text: str) -> str:
    return _color(text, "33")


def cyan(text: str) -> str:
    return _color(text, "36")


def bold(text: str) -> str:
    return _color(text, "1")


def build_status_snapshot(*, now: float | int | None = None) -> dict:
    pid = _read_pid()
    running = bool(pid and _is_running(pid))
    heartbeat = heartbeat_snapshot(now=now)
    queues = collect_queue_metrics()

    if heartbeat["stale"]:
        supervisor_status = "stale" if heartbeat["present"] or pid else "stopped"
    elif running:
        supervisor_status = "running"
    elif pid and not _psutil_available():
        # Sin psutil (Python del sistema en vez del venv) no se puede saber:
        # antes decía "DOWN" con el supervisor andando.
        supervisor_status = "unknown"
    elif pid:
        supervisor_status = "down"
    else:
        supervisor_status = "stopped"

    queue_errors = [
        name
        for name, value in queues.items()
        if value.get("status") in {"corrupt", "error"}
    ]
    if supervisor_status in {"stale", "down"} or queue_errors:
        overall = StageStatus.FAILED
    elif supervisor_status == "stopped":
        overall = StageStatus.DEGRADED
    else:
        stage_statuses = {
            str(item.get("status"))
            for item in ((heartbeat.get("data") or {}).get("stages") or [])
        }
        overall = (
            StageStatus.DEGRADED
            if stage_statuses & {StageStatus.DEGRADED.value, StageStatus.FAILED.value}
            else StageStatus.SUCCESS
        )

    return {
        "overall_status": overall.value,
        "exit_code": StageResult("status", overall).exit_code,
        "supervisor": {
            "status": supervisor_status,
            "pid": pid,
            "process_matches": running,
        },
        "heartbeat": {
            key: value
            for key, value in heartbeat.items()
            if key != "data"
        },
        "last_cycle": (heartbeat.get("data") or {}).get("cycle_number"),
        "stages": (heartbeat.get("data") or {}).get("stages", []),
        "queues": queues,
        "queue_errors": queue_errors,
        "deployment": (heartbeat.get("data") or {}).get("deployment"),
    }


def cmd_start(args) -> int:
    report = validate_config(scope="supervisor")
    if not report.ok:
        print(red("Configuración inválida; el supervisor no se inició."))
        for issue in report.errors:
            print(f"  - {issue.field}: {issue.message}")
        print("Ejecutá: python cli.py doctor")
        return 1

    pid = _read_pid()
    if pid and _is_running(pid):
        print(yellow(f"El supervisor ya está corriendo (PID {pid})."))
        return 0

    script = os.path.join(BASE_DIR, "run_24x7.py")
    creationflags = 0
    if os.name == "nt":
        creationflags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    process = subprocess.Popen(
        [PYTHON, script],
        cwd=BASE_DIR,
        creationflags=creationflags,
        close_fds=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    _write_pid(process.pid)
    print(green(f"Supervisor iniciado (PID {process.pid})."))
    return 0


def cmd_stop(args) -> int:
    pid = _read_pid()
    if not pid:
        print(yellow("No hay supervisor registrado."))
        return 0
    if not _is_running(pid):
        print(red(f"El PID {pid} no corresponde al supervisor; no se envió ninguna señal."))
        return 1

    try:
        import psutil

        process = psutil.Process(pid)
        children = process.children(recursive=True)
        for child in children:
            child.terminate()
        process.terminate()
        _gone, alive = psutil.wait_procs([process, *children], timeout=8)
        for remaining in alive:
            remaining.kill()
    except Exception as exc:
        print(red(f"Error al detener el supervisor: {exc}"))
        return 1
    _clear_pid()
    print(green(f"Supervisor detenido (PID {pid})."))
    return 0


def cmd_status(args) -> int:
    snapshot = build_status_snapshot()
    if getattr(args, "json", False):
        print(json.dumps(snapshot, ensure_ascii=False, indent=2, sort_keys=True))
        return int(snapshot["exit_code"])

    supervisor = snapshot["supervisor"]
    print(bold("\n=== AutoPublicador La Voz Riojana ==="))
    color = green if supervisor["status"] == "running" else red
    print(f"  Supervisor: {color(supervisor['status'].upper())} (PID {supervisor['pid'] or '-'})")
    if supervisor["status"] == "unknown":
        print(yellow("  (falta psutil en este Python: usar venv\\Scripts\\python.exe cli.py status)"))
    print(
        f"  Heartbeat: {snapshot['heartbeat']['status']} "
        f"(edad={snapshot['heartbeat']['age_seconds']}s)"
    )
    print(f"  Último ciclo: {snapshot['last_cycle'] or 'sin datos'}")
    print(bold("\n  Etapas:"))
    for stage in snapshot["stages"]:
        print(
            f"    {stage.get('stage', '?'):18} {stage.get('status', '?'):10} "
            f"{stage.get('succeeded', 0)}/{stage.get('selected', 0)}"
        )
    print(bold("\n  Colas:"))
    for name, metrics in snapshot["queues"].items():
        print(f"    {name:10} {json.dumps(metrics, ensure_ascii=False, sort_keys=True)}")
    print()
    return int(snapshot["exit_code"])


def cmd_logs(args) -> int:
    module = args.modulo or "supervisor"
    filename = LOG_FILES.get(module)
    if not filename:
        print(red(f"Módulo desconocido: {module}"))
        return 1
    path = logs_dir() / filename
    if not path.exists():
        print(yellow(f"El log todavía no existe: {path}"))
        return 0 if not getattr(args, "follow", False) else 1
    for line in _tail(path, 40):
        print(line)
    if not getattr(args, "follow", False):
        return 0
    try:
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            handle.seek(0, 2)
            while True:
                line = handle.readline()
                if line:
                    print(line.rstrip())
                else:
                    time.sleep(0.3)
    except FileNotFoundError:
        print(yellow(f"El log no existe: {path}"))
        return 1
    except KeyboardInterrupt:
        return 0


def cmd_run_once(args) -> int:
    if getattr(args, "dry_run", False):
        with tempfile.TemporaryDirectory(prefix="lvr-e2e-local-") as temp_root:
            child_env = os.environ.copy()
            child_env.update(
                {
                    "LVR_DATA_DIR": os.path.join(temp_root, "data"),
                    "LVR_LOGS_DIR": os.path.join(temp_root, "logs"),
                    "LVR_OUTPUT_DIR": os.path.join(temp_root, "output"),
                    "LVR_FOTOS_DIR": os.path.join(temp_root, "fotos"),
                    "LVR_BACKUP_DIR": os.path.join(temp_root, "backups"),
                    "LVR_QUARANTINE_DIR": os.path.join(temp_root, "quarantine"),
                    "PIPELINE_DEPLOYMENT_MODE": "observe",
                    "WEB_PUBLISH_TARGET": "off",
                    "FB_PUBLISH_ENABLED": "false",
                    "IG_PUBLISH_ENABLED": "false",
                    "CANARY_ENABLED": "false",
                    "ALERTS_ENABLED": "false",
                    "PRIVATE_API_KEY": "PENDIENTE",
                    "WEBAPP_API_KEY": "PENDIENTE",
                    "GEMINI_API_KEY": "PENDIENTE",
                    "FB_PAGE_ACCESS_TOKEN": "PENDIENTE",
                    "IG_ACCESS_TOKEN": "PENDIENTE",
                    "R2_ACCESS_KEY_ID": "PENDIENTE",
                    "R2_SECRET_ACCESS_KEY": "PENDIENTE",
                    "JSON_BACKUP_ENABLED": "false",
                }
            )
            completed = subprocess.run(
                [PYTHON, "-m", "unittest", "tests.test_e2e_local"],
                cwd=BASE_DIR,
                capture_output=True,
                text=True,
                timeout=180,
                env=child_env,
            )
        result = StageResult(
            "local_e2e",
            StageStatus.SUCCESS if completed.returncode == 0 else StageStatus.FAILED,
            received=17,
            selected=17,
            processed=17,
            succeeded=17 if completed.returncode == 0 else 0,
            failed=0 if completed.returncode == 0 else 1,
            error_type=None if completed.returncode == 0 else "local_e2e_failed",
            details={
                "production_calls": False,
                "summary": (completed.stderr or completed.stdout)[-2000:],
            },
        )
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
        return result.exit_code

    report = validate_config(scope="supervisor")
    if not report.ok:
        result = StageResult(
            "run_once",
            StageStatus.FAILED,
            failed=len(report.errors),
            error_type="configuration_error",
            details={"config": report.to_dict(), "production_calls": False},
        )
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
        return result.exit_code
    plan = deployment_plan()
    results = []
    for script, timeout, channel in CYCLE_SCRIPTS:
        if channel and not plan.channel_enabled(channel):
            results.append(
                StageResult(
                    channel,
                    StageStatus.NO_WORK,
                    details={
                        "disabled": True,
                        "deployment_mode": plan.mode.value,
                    },
                )
            )
            continue
        results.append(
            run_stage_process(
                script,
                base_dir=BASE_DIR,
                timeout=timeout,
                extra_env=stage_environment(channel, plan) if channel else None,
            )
        )
    aggregate = aggregate_results("run_once", results)
    payload = aggregate.to_dict()
    if getattr(args, "json", False):
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        for result in results:
            print(
                f"{result.stage:18} {result.status.value:10} "
                f"{result.succeeded}/{result.selected}"
            )
        print(f"Resultado: {aggregate.status.value}")
    return aggregate.exit_code


def cmd_ai_usage(args) -> int:
    """Gasto estimado de IA por etapa y modelo (sólo lectura)."""
    from utils import ai_usage

    report = ai_usage.summary(days=args.days)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(ai_usage.render_text(report))
    return 0


def cmd_doctor(args) -> int:
    result = diagnose_environment(scope=getattr(args, "scope", "all"))
    if getattr(args, "json", False):
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print(bold("Diagnóstico seguro de configuración"))
        print(f"Estado: {result.status.value}")
        for issue in result.details["config"]["errors"]:
            print(red(f"  ERROR {issue['field']}: {issue['message']}"))
        for issue in result.details["config"]["warnings"]:
            print(yellow(f"  AVISO {issue['field']}: {issue['message']}"))
        print(f"Dependencias Python: {result.details['python_dependencies']}")
        print(f"Binarios de sistema: {result.details['system_binaries']}")
        if result.details.get("ytdlp_version"):
            print(f"yt-dlp version: {result.details['ytdlp_version']}")
    return result.exit_code


def cmd_preflight(args) -> int:
    result = run_preflight(getattr(args, "scope", "all"))
    payload = result.to_dict()
    if getattr(args, "json", False):
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print(f"Preflight {args.scope}: {result.status.value}")
        print(
            f"Procesados={result.processed} exitosos={result.succeeded} "
            f"fallidos={result.failed} diferidos={result.deferred}"
        )
    return result.exit_code


def cmd_canary(args) -> int:
    channels = [
        value.strip()
        for value in str(getattr(args, "channels", "") or "").split(",")
        if value.strip()
    ]
    result = run_canary(
        args.input,
        channels,
        dry_run=bool(getattr(args, "dry_run", False)),
        confirm_external_publication=bool(
            getattr(args, "confirm_external_publication", False)
        ),
        cleanup=bool(getattr(args, "cleanup", False)),
    )
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
    return result.exit_code


def cmd_reconcile_facebook(args) -> int:
    try:
        if getattr(args, "report_only", False):
            report = build_facebook_report(
                verify_meta=not bool(getattr(args, "no_verify_meta", False))
            )
            if getattr(args, "output", None):
                destination = Path(args.output).expanduser().resolve()
                destination.parent.mkdir(parents=True, exist_ok=True)
                temporary = destination.with_name(f".{destination.name}.{os.getpid()}.tmp")
                temporary.write_text(
                    json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
                os.replace(temporary, destination)
            print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
            ambiguous = (
                report["counts"]["ambiguous"]
                + report["counts"]["invalid"]
                + report["counts"]["blocked_missing_web_url"]
            )
            return 2 if ambiguous else 0
        result = apply_facebook_decisions(args.apply)
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, JsonStateError, json.JSONDecodeError) as exc:
        result = StageResult(
            "reconcile_facebook",
            StageStatus.FAILED,
            failed=1,
            error_type=type(exc).__name__,
            details={"message": str(exc)},
        )
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
        return result.exit_code


def cmd_alert_test(args) -> int:
    result = alert_test()
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
    return result.exit_code


def cmd_alert_check(args) -> int:
    try:
        result = monitor_operational_state()
    except JsonStateError as exc:
        result = StageResult(
            "alerts",
            StageStatus.FAILED,
            failed=1,
            error_type="state_error",
            details={"message": str(exc)},
        )
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))
    return result.exit_code


def _print_growth_report(report: dict) -> None:
    def fmt(value):
        return "ND" if value is None else f"{value:,.0f}".replace(",", ".")

    cov = report["coverage"]
    print(f"Medición de crecimiento — últimos {report['days']} días (Instagram)")
    print(f"Publicaciones: {cov['publications']}  con alguna medición: {cov['with_any_measurement']}")
    print("Mediciones por cohorte (edad real): " + ", ".join(f"{k}={v}" for k, v in cov["by_cohort"].items()))
    print("Formatos: " + ", ".join(f"{k}={v}" for k, v in sorted(report["content_types"].items())))
    for dim, title in (("content_type", "Formato"), ("source", "Fuente"), ("category", "Categoría"), ("workflow", "Flujo")):
        print(f"\n{title:<22} cohorte   n   mediana     p75      total")
        for key, cohorts in sorted(report["by"][dim].items()):
            for label, st in cohorts.items():
                print(f"{key[:22]:<22} {label:<7} {st['n']:>4} {fmt(st['median']):>9} {fmt(st['p75']):>7} {fmt(st['total']):>10}")
    print("\nExtraordinarias (≥ 3× la mediana de su cohorte):")
    for label, ex in report["extraordinary"].items():
        if ex.get("threshold") is None:
            print(f"  {label}: muestra insuficiente (n={ex['n']})")
            continue
        share = ex["share_of_total"]
        print(f"  {label}: n={ex['n']} mediana={fmt(ex['median'])} umbral={fmt(ex['threshold'])} "
              f"habitual mediana={fmt(ex['habitual']['median'])} aporte extraordinarias={'ND' if share is None else f'{share:.0%}'}")
        for out in ex["outliers"][:5]:
            print(f"     {fmt(out['reach']):>8}  {out['content_type']:<8} {str(out['source'] or 'ND')[:18]:<18} {out['title']}")
    if report["evolution"]:
        print("\nEvolución (piezas con dos o más mediciones):")
        for ev in report["evolution"][:10]:
            print(f"  {fmt(ev['reach_from'])} a {ev['from_age_h']:.0f} h → {fmt(ev['reach_to'])} a {ev['to_age_h']:.0f} h  {ev['title']}")
    for note in report["notes"]:
        print(f"* {note}")


def cmd_kpis(args) -> int:
    from utils.kpis import weekly_report

    if getattr(args, "growth", False):
        from utils.growth_measurement import growth_report

        try:
            report = growth_report(days=args.days)
        except JsonStateError as exc:
            print(red(f"No se pudieron leer las mediciones: {exc}"))
            return 1
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            _print_growth_report(report)
        return 0

    try:
        report = weekly_report(args.weeks)
    except JsonStateError as exc:
        print(red(f"No se pudieron leer las mediciones: {exc}"))
        return 1
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    print("Semana                 Seguidores IG     Seguidores FB     Posts IG/FB  Alcance prom. IG  Interacción IG")
    for week in report:
        def fmt(network):
            data = week["followers"].get(network)
            return f"{data['end']} ({data['delta']:+d})" if data else "sin datos"
        ig = week["instagram"]
        rate = f"{ig['engagement_rate'] * 100:.2f}%" if ig["engagement_rate"] is not None else "-"
        reach = f"{ig['avg_reach']:.0f}" if ig["avg_reach"] is not None else "-"
        print(
            f"{week['week_start']}..{week['week_end'][5:]}  {fmt('instagram'):<16}  {fmt('facebook'):<16}  "
            f"{week['posts']['instagram']:>3}/{week['posts']['facebook']:<3}      {reach:>8}          {rate:>7}"
        )
    return 0


def cmd_queue_cutover(args) -> int:
    try:
        if args.social_reset:
            result = apply_social_reset() if args.apply else build_social_reset_report()
        elif args.keep_latest is not None:
            result = (
                apply_latest_window(args.keep_latest)
                if args.apply
                else build_latest_window_report(args.keep_latest)
            )
        else:
            result = (
                apply_cutover(args.from_date)
                if args.apply
                else build_cutover_report(args.from_date)
            )
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (ValueError, JsonStateError) as exc:
        result = {
            "status": "failed",
            "error_type": type(exc).__name__,
            "message": str(exc),
        }
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 1


def cmd_editorial_route(args) -> int:
    """Modo report-only: procesa noticias_meta.json sin tocar estado productivo."""
    from utils.file_manager import JsonStateError, load_json
    from utils.paths import data_dir

    try:
        noticias = load_json(str(data_dir() / "noticias_meta.json"), [], expected_type=list)
        rows = report_routing(noticias, limit=args.limit)
    except JsonStateError as exc:
        result = {"status": "failed", "error_type": "state_error", "message": str(exc)}
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 1

    payload = {
        "status": "success",
        "report_only": True,
        "evaluated": len(rows),
        "rows": rows,
    }
    if args.output:
        Path(args.output).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True),
            encoding="utf-8",
        )
    if args.json or args.output:
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        for row in rows:
            print(
                f"[{row['editorial_route']:>10}] ig={row['route_by_channel']['instagram']:>9} "
                f"topic#{row['topic_post_number']} {row['route_reason'][:60]:<60} "
                f"{str(row['titulo'] or '')[:70]}"
            )
    return 0


def cmd_media_library(args) -> int:
    if args.action == "search":
        rows = search_library(
            query=args.query,
            seccion=args.seccion,
            fuente=args.fuente,
            topic_key=args.topic_key,
            estado=args.estado,
            only_candidatas=args.candidatas,
            only_publicadas=args.publicadas,
            only_premium=args.premium,
            only_automaticas=args.automaticas,
            window_days=None if args.all_time else 10,
        )
        payload = {"status": "success", "count": len(rows), "rows": rows}
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
        return 0

    # action == "cleanup"
    report = cleanup_expired_assets(dry_run=not args.apply)
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if report.get("status") in {"success", None} else 1


def _safe_data_filename(value: str) -> Path:
    name = Path(str(value or "")).name
    if name != value or not name.endswith(".json"):
        raise ValueError("Se requiere un nombre de archivo .json sin ruta")
    return data_dir() / name


def cmd_backup(args) -> int:
    try:
        targets = (
            [_safe_data_filename(args.file)]
            if args.file
            else sorted(data_dir().glob("*.json"))
        )
        created = []
        for target in targets:
            destination = backup_json(str(target))
            if destination:
                created.append(destination)
        print(
            json.dumps(
                {"status": "success", "backups_created": created},
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    except (ValueError, JsonStateError) as exc:
        print(red(f"Backup falló: {exc}"))
        return 1


def cmd_restore(args) -> int:
    try:
        target = _safe_data_filename(args.target)
        backup = Path(args.backup).expanduser().resolve()
        if not backup.is_file() or backup.suffix.lower() != ".json":
            raise ValueError("El backup indicado no existe o no es JSON")
        restore_json(str(backup), str(target))
        print(green(f"Restaurado {target.name}; se respaldó el estado anterior."))
        return 0
    except (ValueError, JsonStateError) as exc:
        print(red(f"Restauración falló: {exc}"))
        return 1


def cmd_source_probe(args) -> int:
    """Diagnóstico read-only de una fuente oficial (Parte 22). Nunca publica nada."""
    from sources.probe import probe_source

    try:
        result = probe_source(args.source)
    except KeyError as exc:
        print(red(str(exc)))
        return 1

    if getattr(args, "json", False):
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print(bold(f"source-probe: {result['source']}"))
        print(f"  reachable={result['reachable']} strategy={result['strategy']} http_status={result['http_status']}")
        print(f"  items_found={result['items_found']} newest_item_date={result['newest_item_date']!r}")
        print(f"  latency_ms={result['latency_ms']} parse_status={result['parse_status']}")
        if result["warnings"]:
            print(yellow(f"  warnings: {result['warnings']}"))
    return 0 if result["reachable"] or result["parse_status"] == "not_modified" else 1


def cmd_archive_index(args) -> int:
    """Índice derivado de contexto editorial: reconstruible, nunca autoritativo."""
    from editorial_context.archive_backfill import backfill_from_cms_api
    from editorial_context.db import rebuild_database
    from editorial_context.metrics import editorial_metrics_summary, source_metrics_summary

    if args.action == "rebuild":
        path = rebuild_database()
        print(json.dumps({"status": "success", "rebuilt_at": str(path)}, ensure_ascii=False, indent=2))
        return 0
    if args.action == "backfill-cms":
        report = backfill_from_cms_api(max_pages=args.max_pages)
        print(json.dumps({"status": "success", **report.to_dict()}, ensure_ascii=False, indent=2, sort_keys=True))
        return 0 if not report.errors else 2

    payload = {
        "editorial": editorial_metrics_summary(since_hours=args.since_hours),
        "sources": source_metrics_summary(since_days=args.since_days),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


def cmd_videos(args) -> int:
    script = os.path.join(BASE_DIR, "video_reel_manager.py")
    completed = subprocess.run(
        [PYTHON, script, "--host", args.host, "--port", str(args.port)],
        cwd=BASE_DIR,
    )
    return completed.returncode


def cmd_report(args) -> int:
    """Reporte operativo (correo cada 3 días). Sin --send sólo lo muestra."""
    from utils import mailer, ops_report

    if args.send and not mailer.configured():
        print(red("Falta configurar el correo en .env (REPORT_EMAIL_TO, SMTP_USER, SMTP_PASSWORD)."))
        return 3
    report = ops_report.build(args.days, use_ai=not args.no_ai)
    if not args.send:
        print(report["subject"])
        print()
        print(report["text"])
        return 0
    if not args.force and time.time() - ops_report.last_sent("report") < (args.days * 86400 - 3600):
        print(yellow("El último reporte se envió hace menos de un período; no se reenvía (usar --force)."))
        return 0
    result = mailer.send_email(report["subject"], report["html"], report["text"])
    if result.ok:
        ops_report.mark_sent("report")
        print(green(f"Reporte enviado: {report['subject']}"))
        return 0
    print(red(f"No se pudo enviar el reporte: {result.error_type}"))
    return 3 if result.error_type == "smtp_not_configured" else 1


def cmd_watchdog(args) -> int:
    """Vigilante del supervisor: avisa por correo si deja de funcionar y
    cuando vuelve (un aviso por incidente)."""
    from utils import mailer, ops_report

    news = ops_report.watchdog_check(args.stale_minutes)
    if news is None:
        return 0
    subject, text = news
    result = mailer.send_email(subject, f"<p style=\"font-family:Arial,sans-serif;font-size:15px\">{text}</p>", text)
    print(subject if result.ok else red(f"Aviso no enviado: {result.error_type}"))
    return 0 if result.ok else 1


def cmd_comment_replies(args) -> int:
    from utils import comment_replies as cr

    if args.action == "list":
        pending = [(k, v) for k, v in (cr.load_state().get("comments") or {}).items() if v.get("status") == "suggested"]
        if not pending:
            print("No hay respuestas sugeridas para revisar.")
        for key, entry in pending:
            print(key)
            print(f"  Pregunta: {entry.get('question')}")
            print(f"  Respuesta: {entry.get('reply')}")
            print()
        return 0
    if not args.key:
        print(red("Indicá el comentario (por ejemplo instagram:1789...)."))
        return 1
    outcome = cr.approve(args.key) if args.action == "approve" else cr.reject(args.key)
    print(outcome)
    return 0 if outcome in {"replied", "rejected"} else 1


def cmd_native_stories(args) -> int:
    """Historias nativas de Instagram (stickers reales de publicación, enlace
    y ubicación). Sólo ``login`` y ``live-test``/``delete`` tocan Instagram."""
    from meta import instagrapi_client as igc
    from meta import run_native_stories as rns
    from utils import native_story as ns

    if args.action == "status":
        state = ns.load_state()
        jobs = state.get("jobs") or {}
        counts: dict[str, int] = {}
        for entry in jobs.values():
            counts[entry.get("status", "?")] = counts.get(entry.get("status", "?"), 0) + 1
        print(json.dumps({
            "enabled": ns.enabled(), "dry_run": ns.dry_run(), "include_reels": ns.include_reels(),
            "today": ns.stories_today(state), "max_per_day": ns.max_per_day(), "by_status": counts,
            "blocked_until": state.get("blocked_until"), "block_reason": state.get("block_reason"),
            "session_file": os.path.exists(igc.session_path()),
        }, ensure_ascii=False, indent=2))
        return 0

    if args.action == "preview":
        # Nunca publica: payload + PNG de referencia en output/native_stories_preview/.
        if not args.media_id:
            result = rns.main(force_dry_run=True)
            print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
            return 0 if result.acceptable else 1
        candidate = ns.candidate_for(args.media_id)
        if not candidate:
            print(red("No está en ig_posted.json."))
            return 1
        payload, reason, image = rns.prepare(candidate)
        if payload is None:
            print(red(f"No se puede armar: {reason}"))
            return 1
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        print(green(f"Vista previa: {rns._write_preview(candidate, payload, image)}"))
        return 0

    if args.action == "login":
        # Interactivo: si Instagram pide un código, lo pregunta en consola.
        if not os.getenv("INSTAGRAPI_USERNAME"):
            print(red("Falta INSTAGRAPI_USERNAME en el entorno."))
            return 1
        client = igc.NativeStoryClient(interactive=True)
        if not client.password and not os.path.exists(client.path):
            import getpass

            client.password = getpass.getpass("Contraseña de Instagram (no se guarda): ")
        try:
            client.connect()
        except igc.NativeStoryError as err:
            print(red(f"No se pudo iniciar sesión: {err.kind}/{err.code}"))
            return 1
        ns.clear_blocked()
        print(green(f"Sesión guardada en {client.path}"))
        return 0

    # live-test / delete: publicación externa real.
    if not args.confirm_external_publication or not ns._flag("IG_NATIVE_STORY_LIVE_TEST"):
        print(red("Prueba real: requiere IG_NATIVE_STORY_LIVE_TEST=true y --confirm-external-publication."))
        return 1
    client = igc.NativeStoryClient()
    if args.action == "delete":
        if not args.story_pk:
            print(red("Indicá --story-pk."))
            return 1
        try:
            print(green("Borrada.") if client.delete_story(args.story_pk) else red("Instagram no confirmó el borrado."))
        except igc.NativeStoryError as err:
            print(red(f"No se pudo borrar: {err.kind}/{err.code}"))
            return 1
        return 0
    candidate = ns.candidate_for(args.media_id) if args.media_id else None
    if not candidate:
        print(red("Indicá --media-id de una publicación de ig_posted.json."))
        return 1
    if (ns.load_state().get("jobs") or {}).get(args.media_id, {}).get("status") == ns.STATUS_COMPLETED:
        print(red("Esa publicación ya tiene historia nativa: no se duplica."))
        return 1
    try:
        client.connect()
        payload, reason, image = rns.prepare(candidate, client)
        if payload is None:
            print(red(f"No se puede armar: {reason}"))
            return 1
        outcome = rns.publish_one(client, candidate, payload, attempts=1, image=image)
    except igc.NativeStoryError as err:
        print(red(f"No publicada: {err.kind}/{err.code}"))
        return 1
    print(json.dumps(outcome, ensure_ascii=False, indent=2))
    if outcome.get("status") != ns.STATUS_COMPLETED:
        return 1
    entry = ns.load_state()["jobs"][args.media_id]
    print(green(f"Historia: {entry.get('story_url')}"))
    print("Verificar a mano en la app: tocar el post abre la publicación; el enlace abre "
          f"{payload['link']['url']}; la ubicación abre {(payload.get('location') or {}).get('name', '(sin ubicación)')}.")
    print(f"Para borrarla: python cli.py native-stories delete --story-pk {entry.get('story_pk')} --confirm-external-publication")
    return 0 if not outcome.get("missing") else 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python cli.py",
        description="Control del AutoPublicador La Voz Riojana",
    )
    sub = parser.add_subparsers(dest="cmd", metavar="comando")
    sub.add_parser("start", help="Inicia el supervisor 24x7")
    sub.add_parser("stop", help="Detiene el supervisor")

    status_parser = sub.add_parser("status", help="Estado estructurado del pipeline")
    status_parser.add_argument("--json", action="store_true")

    run_parser = sub.add_parser("run-once", help="Ejecuta un ciclo completo")
    run_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Ejecuta los 17 escenarios locales sin integraciones ni datos reales",
    )
    run_parser.add_argument("--json", action="store_true")

    usage_parser = sub.add_parser("ai-usage", help="Gasto estimado de IA por etapa y modelo")
    usage_parser.add_argument("--days", type=float, default=7)
    usage_parser.add_argument("--json", action="store_true")

    doctor_parser = sub.add_parser("doctor", help="Valida configuración sin publicar")
    doctor_parser.add_argument("--json", action="store_true")
    doctor_parser.add_argument(
        "--scope",
        choices=["core", "all", "supervisor", "rewrite", "web", "facebook", "instagram"],
        default="all",
    )

    preflight_parser = sub.add_parser(
        "preflight",
        help="Verifica entorno e integraciones sin publicar contenido",
    )
    preflight_parser.add_argument("--scope", choices=PREFLIGHT_SCOPES, default="all")
    preflight_parser.add_argument("--json", action="store_true")

    canary_parser = sub.add_parser(
        "canary",
        help="Ejecuta una única noticia canary fuera de las colas generales",
    )
    canary_parser.add_argument("--input", required=True, help="Fixture JSON canary")
    canary_parser.add_argument(
        "--channels",
        required=True,
        help="Lista separada por comas: web,facebook,instagram",
    )
    canary_parser.add_argument("--dry-run", action="store_true")
    canary_parser.add_argument("--cleanup", action="store_true")
    canary_parser.add_argument("--confirm-external-publication", action="store_true")
    canary_parser.add_argument("--json", action="store_true")

    reconcile_parser = sub.add_parser(
        "reconcile-facebook",
        help="Clasifica el backlog de Facebook o aplica decisiones aprobadas",
    )
    reconcile_mode = reconcile_parser.add_mutually_exclusive_group(required=True)
    reconcile_mode.add_argument("--report-only", action="store_true")
    reconcile_mode.add_argument("--apply", help="Archivo JSON de decisiones aprobadas")
    reconcile_parser.add_argument("--output", help="Exporta el reporte JSON")
    reconcile_parser.add_argument(
        "--no-verify-meta",
        action="store_true",
        help="No consulta IDs externos; queda indicado en el reporte",
    )
    reconcile_parser.add_argument("--json", action="store_true")

    kpis_parser = sub.add_parser("kpis", help="KPIs semanales de redes (seguidores, posts, alcance)")
    kpis_parser.add_argument("--weeks", type=int, default=4)
    kpis_parser.add_argument("--json", action="store_true")
    kpis_parser.add_argument("--growth", action="store_true", help="Comparación por edad, formato, fuente y categoría (T01)")
    kpis_parser.add_argument("--days", type=int, default=30)

    cutover_parser = sub.add_parser(
        "queue-cutover",
        help="Archiva colas anteriores a una fecha sin perder trazabilidad",
    )
    cutover_mode = cutover_parser.add_mutually_exclusive_group(required=True)
    cutover_mode.add_argument("--report-only", action="store_true")
    cutover_mode.add_argument("--apply", action="store_true")
    cutover_strategy = cutover_parser.add_mutually_exclusive_group(required=True)
    cutover_strategy.add_argument("--from-date", help="Fecha YYYY-MM-DD")
    cutover_strategy.add_argument(
        "--keep-latest",
        type=int,
        help="Conserva las últimas N noticias según timestamp durable de cola",
    )
    cutover_strategy.add_argument(
        "--social-reset",
        action="store_true",
        help="Deja sin pendientes la cola social (Facebook/Instagram); no toca Web",
    )
    cutover_parser.add_argument("--json", action="store_true")

    alert_test_parser = sub.add_parser(
        "alert-test",
        help="Genera una alerta de prueba sin afectar el pipeline",
    )
    alert_test_parser.add_argument("--json", action="store_true")

    alert_check_parser = sub.add_parser(
        "alert-check",
        help="Evalúa heartbeat, colas y eventos y entrega alertas pendientes",
    )
    alert_check_parser.add_argument("--json", action="store_true")

    editorial_route_parser = sub.add_parser(
        "editorial-route",
        help="Router editorial en modo report-only: nunca modifica colas ni estado",
    )
    editorial_route_parser.add_argument(
        "--report-only",
        action="store_true",
        required=True,
        help="Único modo disponible en esta fase; explícito a propósito",
    )
    editorial_route_parser.add_argument("--limit", type=int, default=None)
    editorial_route_parser.add_argument("--output", help="Ruta opcional para volcar el reporte JSON")
    editorial_route_parser.add_argument("--json", action="store_true")

    media_library_parser = sub.add_parser(
        "media-library",
        help="Busca en la biblioteca multimedia de diez días o limpia assets vencidos",
    )
    media_library_sub = media_library_parser.add_subparsers(dest="action", required=True)

    search_parser = media_library_sub.add_parser("search", help="Búsqueda local unificada")
    search_parser.add_argument("--query", help="Texto libre: título, topic_key, sección o fuente")
    search_parser.add_argument("--seccion")
    search_parser.add_argument("--fuente")
    search_parser.add_argument("--topic-key", dest="topic_key")
    search_parser.add_argument("--estado")
    search_parser.add_argument("--candidatas", action="store_true")
    search_parser.add_argument("--publicadas", action="store_true")
    search_parser.add_argument("--premium", action="store_true")
    search_parser.add_argument("--automaticas", action="store_true")
    search_parser.add_argument(
        "--all-time",
        action="store_true",
        help="Ignora la ventana visual de 10 días (por defecto se aplica)",
    )

    cleanup_parser = media_library_sub.add_parser("cleanup", help="Purga assets vencidos y no referenciados")
    cleanup_parser.add_argument("--apply", action="store_true", help="Sin esta bandera es dry-run (default)")

    video_parser = sub.add_parser("videos", help="Abre la UI local de Reels")
    video_parser.add_argument("--host", default="127.0.0.1")
    video_parser.add_argument("--port", type=int, default=8765)

    logs_parser = sub.add_parser("logs", help="Muestra logs")
    logs_parser.add_argument("modulo", nargs="?", default="supervisor")
    logs_parser.add_argument("--follow", action="store_true")

    backup_parser = sub.add_parser("backup", help="Respalda JSON válidos de data")
    backup_parser.add_argument("--file", help="Nombre de un JSON; sin opción respalda todos")

    restore_parser = sub.add_parser(
        "restore",
        help="Restaura un JSON desde backup y respalda antes el estado actual",
    )
    restore_parser.add_argument("--backup", required=True)
    restore_parser.add_argument("--target", required=True, help="Nombre destino dentro de data")

    source_probe_parser = sub.add_parser(
        "source-probe", help="Diagnóstico read-only de una fuente oficial (Parte 22)"
    )
    source_probe_parser.add_argument("--source", required=True, help="source_id del registry")
    source_probe_parser.add_argument("--json", action="store_true")

    archive_index_parser = sub.add_parser(
        "archive-index", help="Índice derivado de contexto editorial (SQLite, reconstruible)"
    )
    archive_index_sub = archive_index_parser.add_subparsers(dest="action", required=True)
    archive_index_sub.add_parser("rebuild", help="Borra y recrea el esquema vacío (derivado, no autoritativo)")
    backfill_cms_parser = archive_index_sub.add_parser(
        "backfill-cms", help="Ingesta posts desde GET /api/public/posts del CMS propio"
    )
    backfill_cms_parser.add_argument("--max-pages", type=int, default=50, dest="max_pages")
    stats_parser = archive_index_sub.add_parser("stats", help="Métricas editoriales y por fuente (Partes 54/55)")
    stats_parser.add_argument("--since-hours", type=int, default=24, dest="since_hours")
    stats_parser.add_argument("--since-days", type=int, default=7, dest="since_days")

    report_parser = sub.add_parser("report", help="Reporte operativo (correo cada 3 días)")
    report_parser.add_argument("--days", type=int, default=3)
    report_parser.add_argument("--send", action="store_true", help="Envía el correo (si no, sólo lo muestra)")
    report_parser.add_argument("--force", action="store_true", help="Reenvía aunque no haya pasado el período")
    report_parser.add_argument("--no-ai", action="store_true", dest="no_ai", help="Sin resumen de Gemini")

    watchdog_parser = sub.add_parser("watchdog", help="Avisa por correo si el supervisor deja de funcionar")
    watchdog_parser.add_argument("--stale-minutes", type=int, default=120, dest="stale_minutes")

    replies_parser = sub.add_parser("comment-replies", help="Revisa respuestas sugeridas a comentarios")
    replies_parser.add_argument("action", choices=["list", "approve", "reject"])
    replies_parser.add_argument("key", nargs="?", default="")

    native_parser = sub.add_parser("native-stories", help="Historias nativas de Instagram con stickers (instagrapi)")
    native_parser.add_argument("action", choices=["status", "preview", "login", "live-test", "delete"])
    native_parser.add_argument("--media-id", default="", dest="media_id", help="ID de Graph de la publicación")
    native_parser.add_argument("--story-pk", default="", dest="story_pk")
    native_parser.add_argument("--confirm-external-publication", action="store_true", dest="confirm_external_publication")

    args = parser.parse_args(argv)
    commands = {
        "start": cmd_start,
        "stop": cmd_stop,
        "status": cmd_status,
        "run-once": cmd_run_once,
        "doctor": cmd_doctor,
        "ai-usage": cmd_ai_usage,
        "preflight": cmd_preflight,
        "canary": cmd_canary,
        "reconcile-facebook": cmd_reconcile_facebook,
        "kpis": cmd_kpis,
        "queue-cutover": cmd_queue_cutover,
        "alert-test": cmd_alert_test,
        "alert-check": cmd_alert_check,
        "editorial-route": cmd_editorial_route,
        "media-library": cmd_media_library,
        "videos": cmd_videos,
        "logs": cmd_logs,
        "backup": cmd_backup,
        "restore": cmd_restore,
        "source-probe": cmd_source_probe,
        "archive-index": cmd_archive_index,
        "report": cmd_report,
        "watchdog": cmd_watchdog,
        "comment-replies": cmd_comment_replies,
        "native-stories": cmd_native_stories,
    }
    if args.cmd not in commands:
        parser.print_help()
        return 1
    return commands[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
