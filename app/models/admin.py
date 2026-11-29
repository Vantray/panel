from typing import Any

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher
from pydantic import BaseModel, ConfigDict, field_validator

from app.config import settings
from app.db import Session, crud, get_db
from app.utils.jwt import get_admin_payload

# Argon2 for new hashes; bcrypt kept as legacy verifier for existing $2b$ hashes
pwd_context = PasswordHash((Argon2Hasher(), BcryptHasher()))
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/admin/token")  # Admin view url


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class Admin(BaseModel):
    username: str
    is_sudo: bool
    telegram_id: int | None = None
    discord_webhook: str | None = None
    users_usage: int | None = None
    model_config = ConfigDict(from_attributes=True)

    @field_validator("users_usage", mode="before")
    def cast_to_int(cls, v: Any) -> Any:
        if v is None:  # Allow None values
            return v
        if isinstance(v, float):  # Allow float to int conversion
            return int(v)
        if isinstance(v, int):  # Allow integers directly
            return v
        raise ValueError("must be an integer or a float, not a string")  # Reject strings

    @classmethod
    def get_admin(cls, token: str, db: Session) -> Admin | None:
        payload = get_admin_payload(token)
        if not payload:
            return None

        if payload["username"] in settings.sudoers and payload["is_sudo"] is True:
            return cls(username=payload["username"], is_sudo=True)

        dbadmin = crud.get_admin(db, payload["username"])
        if not dbadmin:
            return None

        created_at = payload.get("created_at")
        if dbadmin.password_reset_at:
            if not created_at:
                return None
            if dbadmin.password_reset_at > created_at:
                return None

        return cls.model_validate(dbadmin)

    @classmethod
    def get_current(cls, db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)) -> Admin:
        admin = cls.get_admin(token, db)
        if not admin:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return admin

    @classmethod
    def check_sudo_admin(cls, db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)) -> Admin:
        admin = cls.get_admin(token, db)
        if not admin:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if not admin.is_sudo:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You're not allowed")
        return admin


class AdminCreate(Admin):
    password: str
    telegram_id: int | None = None
    discord_webhook: str | None = None

    @property
    def hashed_password(self) -> str:
        return pwd_context.hash(self.password)

    @field_validator("discord_webhook")
    @classmethod
    def validate_discord_webhook(cls, value: str | None) -> str | None:
        if value and not value.startswith("https://discord.com"):
            raise ValueError("Discord webhook must start with 'https://discord.com'")
        return value


class AdminModify(BaseModel):
    password: str | None = None
    is_sudo: bool
    telegram_id: int | None = None
    discord_webhook: str | None = None

    @property
    def hashed_password(self) -> str | None:
        if self.password:
            return pwd_context.hash(self.password)
        return None

    @field_validator("discord_webhook")
    @classmethod
    def validate_discord_webhook(cls, value: str | None) -> str | None:
        if value and not value.startswith("https://discord.com"):
            raise ValueError("Discord webhook must start with 'https://discord.com'")
        return value


class AdminPartialModify(AdminModify):
    __annotations__ = {k: v | None for k, v in AdminModify.__annotations__.items()}


class AdminInDB(Admin):
    username: str
    hashed_password: str

    def verify_password(self, plain_password: str | bytes) -> bool:
        return pwd_context.verify(plain_password, self.hashed_password)

    def verify_and_update_password(self, plain_password: str | bytes) -> tuple[bool, str | None]:
        """Verify the password and return (valid, updated_hash).

        updated_hash is set when the stored hash uses a legacy scheme (e.g. bcrypt)
        or outdated parameters and should be replaced with the current hasher.
        """
        return pwd_context.verify_and_update(plain_password, self.hashed_password)


class AdminValidationResult(BaseModel):
    username: str
    is_sudo: bool
