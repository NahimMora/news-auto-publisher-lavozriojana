"""
Renueva el token de Meta que usan Facebook e Instagram (sin que vuelva a vencer).

Uso (en C:\\LVR):
    venv\\Scripts\\python.exe scripts\\renew_meta_token.py            # pide el token pegado
    venv\\Scripts\\python.exe scripts\\renew_meta_token.py --check    # sólo muestra el estado actual

Pasos previos: en https://developers.facebook.com/tools/explorer/ elegir la app
AutoPublicador_LVR, "User Token", con los permisos pages_show_list,
pages_read_engagement, pages_manage_posts, pages_manage_engagement,
instagram_basic, instagram_content_publish, instagram_manage_insights,
instagram_manage_comments y business_management; "Generate Access Token" y
copiarlo.

El script:
1. canjea ese token corto por uno de usuario de larga duración (60 días),
2. pide el token de la página FB_PAGE_ID con ese token largo: un token de
   página obtenido así NO vence (``expires_at`` = 0),
3. verifica con ``debug_token`` que sea válido y que no venza, y que lea la
   cuenta de Instagram IG_ACCOUNT_ID,
4. hace una copia del .env (``.env.bak-<fecha>``) y reemplaza
   FB_PAGE_ACCESS_TOKEN e IG_ACCESS_TOKEN.

Nunca imprime el token. Si algo falla, no toca el .env.
"""
from __future__ import annotations

import argparse
import getpass
import os
import shutil
import sys

from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import requests  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

ENV_PATH = os.path.join(ROOT, ".env")

GRAPH = "https://graph.facebook.com/v19.0"
TOKEN_VARS = ("FB_PAGE_ACCESS_TOKEN", "IG_ACCESS_TOKEN")


class RenewError(RuntimeError):
    pass


def _get(path: str, params: dict, *, get=requests.get) -> dict:
    data = get(f"{GRAPH}/{path.lstrip('/')}", params=params, timeout=30).json()
    if isinstance(data, dict) and data.get("error"):
        err = data["error"]
        raise RenewError(f"Meta respondió error {err.get('code')}: {str(err.get('message') or '')[:200]}")
    return data


def app_credentials() -> tuple[str, str]:
    app_id, secret = os.getenv("FB_APP_ID", "").strip(), os.getenv("FB_APP_SECRET", "").strip()
    if not app_id or not secret:
        raise RenewError("Faltan FB_APP_ID / FB_APP_SECRET en el .env")
    return app_id, secret


def debug(token: str, *, get=requests.get) -> dict:
    app_id, secret = app_credentials()
    return (_get("debug_token", {"input_token": token, "access_token": f"{app_id}|{secret}"}, get=get).get("data") or {})


def exchange_long_lived(short_token: str, *, get=requests.get) -> str:
    app_id, secret = app_credentials()
    data = _get("oauth/access_token", {"grant_type": "fb_exchange_token", "client_id": app_id,
                                       "client_secret": secret, "fb_exchange_token": short_token}, get=get)
    token = str(data.get("access_token") or "")
    if not token:
        raise RenewError("Meta no devolvió el token de larga duración")
    return token


def page_token(long_user_token: str, page_id: str, *, get=requests.get) -> str:
    url_params = {"access_token": long_user_token, "fields": "id,name,access_token", "limit": 100}
    data = _get("me/accounts", url_params, get=get)
    for page in data.get("data") or []:
        if str(page.get("id")) == str(page_id) and page.get("access_token"):
            return str(page["access_token"])
    raise RenewError(f"El usuario del token no administra la página {page_id} (o faltan permisos de páginas)")


def renew(short_token: str, *, get=requests.get) -> tuple[str, dict]:
    """Devuelve (token_de_página, info) validado. No escribe nada."""
    page_id = os.getenv("FB_PAGE_ID", "").strip()
    if not page_id:
        raise RenewError("Falta FB_PAGE_ID en el .env")
    first = debug(short_token, get=get)
    if not first.get("is_valid"):
        raise RenewError("El token pegado no es válido (¿se copió completo?)")
    if str(first.get("type") or "").upper() == "PAGE":
        raise RenewError("Pegaste un token de PÁGINA: hace falta el token de USUARIO del Explorador")
    long_user = exchange_long_lived(short_token, get=get)
    token = page_token(long_user, page_id, get=get)
    info = debug(token, get=get)
    if not info.get("is_valid"):
        raise RenewError("El token de página obtenido no es válido")
    ig_id = os.getenv("IG_ACCOUNT_ID", "").strip()
    if ig_id:
        account = _get(ig_id, {"fields": "id,username", "access_token": token}, get=get)
        info["ig_username"] = account.get("username") or ""
    info["scopes"] = sorted(info.get("scopes") or [])
    return token, info


def write_env(token: str, *, path: str = ENV_PATH) -> str:
    """Copia de respaldo y reemplazo atómico de las dos variables."""
    backup = f"{path}.bak-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    shutil.copy2(path, backup)
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines(keepends=True)
    found = set()
    out = []
    for line in lines:
        name = line.split("=", 1)[0].strip()
        if name in TOKEN_VARS and "=" in line:
            out.append(f"{name}={token}\n")
            found.add(name)
        else:
            out.append(line)
    for name in TOKEN_VARS:
        if name not in found:
            if out and not out[-1].endswith("\n"):
                out[-1] += "\n"
            out.append(f"{name}={token}\n")
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.writelines(out)
    os.replace(tmp, path)
    return backup


def describe(info: dict) -> str:
    expires = int(info.get("expires_at") or 0)
    when = "no vence" if expires == 0 else datetime.fromtimestamp(expires).strftime("vence el %d/%m/%Y %H:%M")
    return f"tipo={info.get('type')} válido={info.get('is_valid')} {when}"


def main(argv: list[str] | None = None) -> int:
    load_dotenv(ENV_PATH)
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="sólo mostrar el estado de los tokens actuales")
    parser.add_argument("--token", help="token de usuario (si no, se pide sin mostrarlo)")
    parser.add_argument("--dry-run", action="store_true", help="validar todo sin escribir el .env")
    args = parser.parse_args(argv)
    try:
        if args.check:
            for name in TOKEN_VARS:
                value = os.getenv(name, "").strip()
                info = debug(value) if value else {}
                print(f"{name}: {describe(info) if info else 'sin configurar'}"
                      + (f" — {info['error'].get('message', '')[:120]}" if info.get("error") else ""))
            return 0
        short = (args.token or getpass.getpass("Pegá el token de usuario del Explorador (no se muestra): ")).strip()
        if not short:
            print("No se pegó ningún token.")
            return 2
        token, info = renew(short)
        print(f"Token de página OK: {describe(info)}")
        if info.get("ig_username"):
            print(f"Instagram: @{info['ig_username']}")
        missing = {"pages_manage_posts", "instagram_content_publish"} - set(info["scopes"])
        if missing:
            print(f"ATENCIÓN: faltan permisos {sorted(missing)}; volvé a generar el token con esos permisos.")
            return 3
        if int(info.get("expires_at") or 0) != 0:
            print("ATENCIÓN: el token de página tiene vencimiento (no debería). Se guarda igual, pero revisá la app.")
        if args.dry_run:
            print("--dry-run: no se modificó el .env")
            return 0
        backup = write_env(token)
        print(f".env actualizado (copia en {os.path.basename(backup)}). El próximo ciclo ya publica con el token nuevo.")
        return 0
    except (RenewError, requests.RequestException) as exc:
        print(f"No se renovó el token: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
