import json
import logging

from .models import OperationLog

logger = logging.getLogger(__name__)


def log_operation(user, module_name: str, action: str, target_id: str = "", detail: str = "") -> None:
    try:
        OperationLog.objects.create(
            operator=user if getattr(user, "is_authenticated", False) else None,
            module_name=module_name,
            action=action,
            target_id=str(target_id or ""),
            detail=detail,
        )
    except Exception as exc:  # pragma: no cover
        logger.exception("write operation log failed: %s", exc)


def to_json_text(payload) -> str:
    return json.dumps(payload, ensure_ascii=False)
