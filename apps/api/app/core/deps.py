import uuid
from typing import Annotated

from fastapi import Depends

from app.core.errors import AuthenticationError, AuthorizationError
from app.core.logging import get_logger, request_id_ctx
from app.core.security import verify_token

logger = get_logger("app.core.deps")


def get_request_id() -> str:
    request_id = str(uuid.uuid4())
    request_id_ctx.set(request_id)
    return request_id


def get_current_token(token: str | None = None) -> dict:
    if not token:
        raise AuthenticationError("Missing authentication token")
    try:
        payload = verify_token(token)
        return payload.model_dump()
    except AuthenticationError:
        raise
    except Exception as e:
        logger.error("Token verification failed", error=str(e))
        raise AuthenticationError("Invalid authentication token")


def get_current_user_id(token_payload: dict) -> str:
    user_id = token_payload.get("sub")
    if not user_id:
        raise AuthorizationError("User ID not found in token")
    return str(user_id)


def get_current_user_info(token_payload: dict) -> dict:
    user_id = token_payload.get("sub")
    if not user_id:
        raise AuthorizationError("User ID not found in token")
    user_info = {
        "user_id": str(user_id),
        "email": token_payload.get("email"),
    }
    if token_payload.get("app_metadata"):
        user_info["app_metadata"] = token_payload["app_metadata"]
    if token_payload.get("user_metadata"):
        user_info["user_metadata"] = token_payload["user_metadata"]
    if token_payload.get("roles"):
        user_info["roles"] = token_payload["roles"]
    return user_info


CurrentToken = Annotated[dict, Depends(get_current_token)]
CurrentUserID = Annotated[str, Depends(get_current_user_id)]
CurrentUserInfo = Annotated[dict, Depends(get_current_user_info)]
RequestID = Annotated[str, Depends(get_request_id)]
