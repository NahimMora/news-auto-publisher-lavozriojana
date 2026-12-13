"""C2. La confirmación usa una credencial distinta y nunca reenvía una reserva."""
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from urllib.parse import urlsplit

from utils.queue_events import reserve_web, confirm_web_identity


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def envelope(payload):
    data = dict(payload)
    meta = data.pop("metadata")
    uid = meta["externalId"]
    rev = meta.get("revision", 1)
    if not re.fullmatch("[a-zA-Z0-9:_-]{1,128}", uid) or type(rev) is not int or rev < 1:
        raise ValueError("Identidad inválida")
    data.pop("publishedAt", None)
    public_blocks = {key: meta[key] for key in ("editorialV1", "guide") if key in meta}
    if public_blocks:
        data["metadata"] = public_blocks
    return dict(version=2, externalId=uid, revision=rev, expectedRevision=rev-1,
                digest=fingerprint(data), article=data, reason=meta.get("reason", "initial"))


def piece_id(uid, revision, channel, workflow, purpose):
    return fingerprint([uid, revision, channel, workflow, purpose])


def submit(payload, base, post):
    from .publisher import OperationResult, StageStatus
    hold = OperationResult(StageStatus.FAILED, error_type="cms_reconciliation_required")
    write, read = (os.getenv(k, "") for k in ("EDITORIAL_IMPORT_KEY", "EDITORIAL_CONFIRM_KEY"))
    try:
        root = urlsplit(base)
        if (root.scheme != "https" or root.username or not root.hostname or root.path.strip("/")
                or root.query or root.fragment or min(len(read), len(write)) < 32 or read == write):
            return hold
        body = envelope(payload)
        query = {k: body[k] for k in ("externalId", "revision", "digest")}
        pid = piece_id(body["externalId"], body["revision"], "web", "import", "article")
        reservation = reserve_web(pid, query["digest"])

        def call(key, data):
            return post(base.rstrip("/") + "/api/private/import-v2", json=data,
                        headers={"x-api-key": key}, timeout=15, allow_redirects=False)

        if reservation:
            try:
                posted = call(write, body)
                if posted.status_code == 429:
                    hold.details["retry_after"] = posted.headers.get("Retry-After")
                    return hold
                if posted.status_code not in (200, 201):
                    return hold
            except OSError:
                pass  # La transacción puede haberse confirmado.
        response = call(read, query)
        if response.status_code == 429:
            hold.details["retry_after"] = response.headers.get("Retry-After")
            return hold
        if response.status_code != 200:
            return hold
        result = response.json()
        proof = result["data"]
        if (result["ok"] is not True or proof["version"] != 2 or
                any(type(proof[k]) is not type(v) or proof[k] != v for k, v in query.items()) or
                proof["status"] != "PUBLISHED" or proof["decision"] != "approved" or
                type(proof["id"]) is not int or proof["id"] <= 0 or
                not re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", proof["slug"]) or
                proof["url"] != base.rstrip("/") + "/noticias/" + proof["slug"] or
                datetime.fromisoformat(proof["publishedAt"].replace("Z", "+00:00")) > datetime.now(timezone.utc)):
            return hold
        confirm_web_identity(pid, query["digest"], proof["id"])
        return OperationResult(StageStatus.SUCCESS, external_id=str(proof["id"]),
                               public_url=proof["url"], response=result)
    except (TypeError, KeyError, ValueError, AttributeError, OSError):
        return hold
