"""Última verificación local antes de abrir un cliente social."""
from functools import wraps
import os
from utils.operation_result import OperationResult
from utils.stage_result import StageStatus


def channel_guard(channel):
    def protect(action):
        @wraps(action)
        def execute(*args,**kwargs):
            from utils.deployment import deployment_plan
            if os.getenv("STRICT_CHANNEL_GUARD") == "true":
                plan=deployment_plan()
                if plan.errors or not plan.channel_enabled(channel):
                    return OperationResult(StageStatus.NO_WORK,error_type="channel_disabled")
            return action(*args,**kwargs)
        return execute
    return protect
