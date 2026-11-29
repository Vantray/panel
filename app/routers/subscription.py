import re
from typing import TYPE_CHECKING, Any, cast

from fastapi import APIRouter, Depends, Header, Path, Request, Response
from fastapi.responses import HTMLResponse
from packaging.version import Version

from app.config import settings
from app.db import Session, crud, get_db
from app.dependencies import get_validated_sub, validate_dates
from app.models.user import SubscriptionUserResponse, UserResponse
from app.subscription.share import encode_title, generate_subscription
from app.templates import render_template

if TYPE_CHECKING:
    from app.db.models import User as DBUser

client_config: dict[str, dict[str, Any]] = {
    "clash-meta": {"config_format": "clash-meta", "media_type": "text/yaml", "as_base64": False, "reverse": False},
    "sing-box": {"config_format": "sing-box", "media_type": "application/json", "as_base64": False, "reverse": False},
    "clash": {"config_format": "clash", "media_type": "text/yaml", "as_base64": False, "reverse": False},
    "v2ray": {"config_format": "v2ray", "media_type": "text/plain", "as_base64": True, "reverse": False},
    "outline": {"config_format": "outline", "media_type": "application/json", "as_base64": False, "reverse": False},
    "v2ray-json": {
        "config_format": "v2ray-json",
        "media_type": "application/json",
        "as_base64": False,
        "reverse": False,
    },
}

router: APIRouter = APIRouter(tags=["Subscription"], prefix=f"/{settings.xray_subscription_path}")


def get_subscription_user_info(user: UserResponse) -> dict[str, int]:
    """Retrieve user subscription information including upload, download, total data, and expiry."""
    return {
        "upload": 0,
        "download": user.used_traffic,
        "total": user.data_limit if user.data_limit is not None else 0,
        "expire": user.expire if user.expire is not None else 0,
    }


@router.get("/{token}/")
@router.get("/{token}", include_in_schema=False)
def user_subscription(
    request: Request,
    db: Session = Depends(get_db),
    dbuser: DBUser = Depends(get_validated_sub),
    user_agent: str = Header(default=""),
) -> Response:
    """Provides a subscription link based on the user agent (Clash, V2Ray, etc.)."""
    user: UserResponse = UserResponse.model_validate(dbuser)

    accept_header = request.headers.get("Accept", "")
    if "text/html" in accept_header:
        return HTMLResponse(render_template(settings.subscription_page_template, {"user": user}))

    crud.update_user_sub(db, dbuser, user_agent)
    response_headers = {
        "content-disposition": f'attachment; filename="{user.username}"',
        "profile-web-page-url": str(request.url),
        "support-url": settings.sub_support_url,
        "profile-title": encode_title(settings.sub_profile_title),
        "profile-update-interval": settings.sub_update_interval,
        "subscription-userinfo": "; ".join(f"{key}={val}" for key, val in get_subscription_user_info(user).items()),
    }

    if re.match(r"^([Cc]lash-verge|[Cc]lash[-\.]?[Mm]eta|[Ff][Ll][Cc]lash|[Mm]ihomo)", user_agent):
        conf = generate_subscription(user=user, config_format="clash-meta", as_base64=False, reverse=False)
        return Response(content=conf, media_type="text/yaml", headers=response_headers)

    elif re.match(r"^([Cc]lash|[Ss]tash)", user_agent):
        conf = generate_subscription(user=user, config_format="clash", as_base64=False, reverse=False)
        return Response(content=conf, media_type="text/yaml", headers=response_headers)

    elif re.match(r"^(SFA|SFI|SFM|SFT|[Kk]aring|[Hh]iddify[Nn]ext)", user_agent):
        conf = generate_subscription(user=user, config_format="sing-box", as_base64=False, reverse=False)
        return Response(content=conf, media_type="application/json", headers=response_headers)

    elif re.match(r"^(SS|SSR|SSD|SSS|Outline|Shadowsocks|SSconf)", user_agent):
        conf = generate_subscription(user=user, config_format="outline", as_base64=False, reverse=False)
        return Response(content=conf, media_type="application/json", headers=response_headers)

    elif (settings.use_custom_json_default or settings.use_custom_json_for_v2rayn) and re.match(
        r"^v2rayN/(\d+\.\d+)", user_agent
    ):
        version_str = cast(re.Match[str], re.match(r"^v2rayN/(\d+\.\d+)", user_agent)).group(1)
        if Version(version_str) >= Version("6.40"):
            conf = generate_subscription(user=user, config_format="v2ray-json", as_base64=False, reverse=False)
            return Response(content=conf, media_type="application/json", headers=response_headers)
        else:
            conf = generate_subscription(user=user, config_format="v2ray", as_base64=True, reverse=False)
            return Response(content=conf, media_type="text/plain", headers=response_headers)

    elif (settings.use_custom_json_default or settings.use_custom_json_for_v2rayng) and re.match(
        r"^v2rayNG/(\d+\.\d+\.\d+)", user_agent
    ):
        version_str = cast(re.Match[str], re.match(r"^v2rayNG/(\d+\.\d+\.\d+)", user_agent)).group(1)
        if Version(version_str) >= Version("1.8.29"):
            conf = generate_subscription(user=user, config_format="v2ray-json", as_base64=False, reverse=False)
            return Response(content=conf, media_type="application/json", headers=response_headers)
        elif Version(version_str) >= Version("1.8.18"):
            conf = generate_subscription(user=user, config_format="v2ray-json", as_base64=False, reverse=True)
            return Response(content=conf, media_type="application/json", headers=response_headers)
        else:
            conf = generate_subscription(user=user, config_format="v2ray", as_base64=True, reverse=False)
            return Response(content=conf, media_type="text/plain", headers=response_headers)

    elif re.match(r"^[Ss]treisand", user_agent):
        if settings.use_custom_json_default or settings.use_custom_json_for_streisand:
            conf = generate_subscription(user=user, config_format="v2ray-json", as_base64=False, reverse=False)
            return Response(content=conf, media_type="application/json", headers=response_headers)
        else:
            conf = generate_subscription(user=user, config_format="v2ray", as_base64=True, reverse=False)
            return Response(content=conf, media_type="text/plain", headers=response_headers)

    elif (settings.use_custom_json_default or settings.use_custom_json_for_happ) and re.match(
        r"^Happ/(\d+\.\d+\.\d+)", user_agent
    ):
        version_str = cast(re.Match[str], re.match(r"^Happ/(\d+\.\d+\.\d+)", user_agent)).group(1)
        if Version(version_str) >= Version("1.63.1"):
            conf = generate_subscription(user=user, config_format="v2ray-json", as_base64=False, reverse=False)
            return Response(content=conf, media_type="application/json", headers=response_headers)
        else:
            conf = generate_subscription(user=user, config_format="v2ray", as_base64=True, reverse=False)
            return Response(content=conf, media_type="text/plain", headers=response_headers)

    else:
        conf = generate_subscription(user=user, config_format="v2ray", as_base64=True, reverse=False)
        return Response(content=conf, media_type="text/plain", headers=response_headers)


@router.get("/{token}/info", response_model=SubscriptionUserResponse)
def user_subscription_info(
    dbuser: DBUser = Depends(get_validated_sub),
) -> Any:
    """Retrieves detailed information about the user's subscription."""
    return dbuser


@router.get("/{token}/usage")
def user_get_usage(
    dbuser: DBUser = Depends(get_validated_sub), start: str = "", end: str = "", db: Session = Depends(get_db)
) -> dict[str, Any]:
    """Fetches the usage statistics for the user within a specified date range."""
    start_dt, end_dt = validate_dates(start, end)

    usages = crud.get_user_usages(db, dbuser, start_dt, end_dt)

    return {"usages": usages, "username": dbuser.username}


@router.get("/{token}/{client_type}")
def user_subscription_with_client_type(
    request: Request,
    dbuser: DBUser = Depends(get_validated_sub),
    client_type: str = Path(..., pattern="sing-box|clash-meta|clash|outline|v2ray|v2ray-json"),
    db: Session = Depends(get_db),
    user_agent: str = Header(default=""),
) -> Response:
    """Provides a subscription link based on the specified client type (e.g., Clash, V2Ray)."""
    user: UserResponse = UserResponse.model_validate(dbuser)

    response_headers = {
        "content-disposition": f'attachment; filename="{user.username}"',
        "profile-web-page-url": str(request.url),
        "support-url": settings.sub_support_url,
        "profile-title": encode_title(settings.sub_profile_title),
        "profile-update-interval": settings.sub_update_interval,
        "subscription-userinfo": "; ".join(f"{key}={val}" for key, val in get_subscription_user_info(user).items()),
    }

    config = client_config.get(client_type)
    assert config  # client_type is restricted by the path pattern above
    conf = generate_subscription(
        user=user, config_format=config["config_format"], as_base64=config["as_base64"], reverse=config["reverse"]
    )

    return Response(content=conf, media_type=config["media_type"], headers=response_headers)
