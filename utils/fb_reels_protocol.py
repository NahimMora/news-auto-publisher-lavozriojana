"""Protocolo opcional de Page Reels. Sin reintento de finish."""
import re
import requests
from utils.operation_result import OperationResult
from utils.stage_result import StageStatus
from utils.safe_http import validate_public_http_url


def upload(api, page, token, video, description, timeout, backoff):
    from utils.deployment import deployment_plan
    plan=deployment_plan()
    if plan.errors or not plan.channel_enabled("facebook"):
        return OperationResult(StageStatus.NO_WORK,error_type="channel_disabled")
    if (not re.fullmatch(r"https://graph\.facebook\.com/v27\.0",api) or
            not str(page).isdigit() or not token or not video.startswith("https://")):
        return OperationResult(StageStatus.FAILED,error_type="configuration_error")
    media_id=""
    endpoint=api+"/"+str(page)+"/video_reels"
    auth={"Authorization":"OAuth "+token}

    def request(method,url,**kwargs):
        response=method(url,timeout=timeout,allow_redirects=False,**kwargs)
        if response.status_code==429:
            backoff()
        if response.status_code in (401,403):
            raise PermissionError()
        if response.status_code not in (200,201):
            raise ValueError("Fase sin confirmar")
        result=response.json()
        if type(result) is not dict:
            raise ValueError("Formato desconocido")
        return result
    try:
        validate_public_http_url(video)
        start=request(requests.post,endpoint,headers=auth,data={"upload_phase":"start"})
        media_id=str(start.get("video_id") or "")
        address=start.get("upload_url")
        if not media_id.isdigit() or address not in (
            f"https://rupload.facebook.com/video-upload/{media_id}",
            f"https://rupload.facebook.com/video-upload/v27.0/{media_id}"):
            raise ValueError("Destino de carga no permitido")
        if request(requests.post,address,headers={**auth,"file_url":video}).get("success") is not True:
            raise ValueError("Carga sin confirmar")
        result=request(requests.post,endpoint,headers=auth,data={"upload_phase":"finish",
                       "video_id":media_id,"video_state":"PUBLISHED","description":description})
        if result.get("success") is not True:
            raise ValueError("Cierre sin confirmar")
        proof=request(requests.get,api+"/"+media_id,headers=auth,params={"fields":"id,status"})
        status=proof.get("status") or {}
        if (str(proof.get("id"))==media_id and status.get("video_status")=="ready"
                and (status.get("publishing_phase") or {}).get("status")=="complete"):
            return OperationResult(StageStatus.SUCCESS,external_id=media_id)
    except PermissionError:
        return OperationResult(StageStatus.FAILED,error_type="invalid_credential",
                               details={"publication_outcome":"unknown"})
    except (ValueError,TypeError,AttributeError,requests.RequestException):
        pass
    return OperationResult(StageStatus.DEGRADED,error_type="reconciliation_required",
        details={"publication_outcome":"unknown","reference":media_id if media_id.isdigit() else None})
