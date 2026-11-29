import time
from base64 import b64decode, b64encode
from datetime import timedelta
from functools import cache
from hashlib import sha256
from math import ceil
from typing import Any

import jwt

from app.config import settings
from app.utils.helpers import utcfromtimestamp, utcnow


@cache
def get_secret_key() -> str:
    from app.db import GetDB, get_jwt_secret_key

    with GetDB() as db:
        return get_jwt_secret_key(db)


def create_admin_token(username: str, is_sudo: bool = False) -> str:
    data = {"sub": username, "access": "sudo" if is_sudo else "admin", "iat": utcnow()}
    if settings.jwt_access_token_expire_minutes > 0:
        expire = utcnow() + timedelta(minutes=settings.jwt_access_token_expire_minutes)
        data["exp"] = expire
    encoded_jwt = jwt.encode(data, get_secret_key(), algorithm="HS256")
    return encoded_jwt


def get_admin_payload(token: str) -> dict[str, Any] | None:
    try:
        payload = jwt.decode(token, get_secret_key(), algorithms=["HS256"])
        username = payload.get("sub")
        access = payload.get("access")
        if not username or access not in ("admin", "sudo"):
            return None
        try:
            created_at = utcfromtimestamp(payload["iat"])
        except KeyError:
            created_at = None

        return {"username": username, "is_sudo": access == "sudo", "created_at": created_at}
    except jwt.exceptions.PyJWTError:
        return None


def create_subscription_token(username: str) -> str:
    data = username + "," + str(ceil(time.time()))
    data_b64_str = b64encode(data.encode("utf-8"), altchars=b"-_").decode("utf-8").rstrip("=")
    data_b64_sign = b64encode(
        sha256((data_b64_str + get_secret_key()).encode("utf-8")).digest(), altchars=b"-_"
    ).decode("utf-8")[:10]
    data_final = data_b64_str + data_b64_sign
    return data_final


def get_subscription_payload(token: str) -> dict[str, Any] | None:
    try:
        if len(token) < 15:
            return None

        if token.startswith("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9."):
            payload = jwt.decode(token, get_secret_key(), algorithms=["HS256"])
            if payload.get("access") == "subscription":
                return {"username": payload["sub"], "created_at": utcfromtimestamp(payload["iat"])}
            else:
                return None
        else:
            u_token = token[:-10]
            u_signature = token[-10:]
            try:
                u_token_dec = b64decode(
                    (u_token.encode("utf-8") + b"=" * (-len(u_token.encode("utf-8")) % 4)),
                    altchars=b"-_",
                    validate=True,
                )
                u_token_dec_str = u_token_dec.decode("utf-8")
            except Exception:
                return None
            u_token_resign = b64encode(
                sha256((u_token + get_secret_key()).encode("utf-8")).digest(), altchars=b"-_"
            ).decode("utf-8")[:10]
            if u_signature == u_token_resign:
                u_username = u_token_dec_str.split(",")[0]
                u_created_at = int(u_token_dec_str.split(",")[1])
                return {"username": u_username, "created_at": utcfromtimestamp(u_created_at)}
            else:
                return None
    except jwt.exceptions.PyJWTError:
        return None
