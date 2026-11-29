from abc import ABC, abstractmethod
from enum import Enum
from uuid import UUID

from xray_api.proto.common.serial.typed_message_pb2 import TypedMessage

from pydantic import BaseModel

from xray_api.proto.common.serial.typed_message_pb2 import TypedMessage
from xray_api.proto.proxy.shadowsocks.config_pb2 import Account as ShadowsocksAccountPb2
from xray_api.proto.proxy.shadowsocks.config_pb2 import CipherType as ShadowsocksCiphers
from xray_api.proto.proxy.trojan.config_pb2 import Account as TrojanAccountPb2
from xray_api.proto.proxy.vless.account_pb2 import Account as VLESSAccountPb2
from xray_api.proto.proxy.vmess.account_pb2 import Account as VMessAccountPb2
from xray_api.types.message import Message


class Account(BaseModel, ABC):
    email: str
    level: int = 0

    @property
    @abstractmethod
    def message(self) -> TypedMessage: ...

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} {self.email}>"


class VMessAccount(Account):
    id: UUID

    @property
    def message(self) -> TypedMessage:
        return Message(VMessAccountPb2(id=str(self.id)))


class XTLSFlows(Enum):
    NONE = ""
    VISION = "xtls-rprx-vision"


class VLESSAccount(Account):
    id: UUID
    flow: XTLSFlows = XTLSFlows.NONE

    @property
    def message(self) -> TypedMessage:
        return Message(VLESSAccountPb2(id=str(self.id), flow=self.flow.value))


class TrojanAccount(Account):
    password: str

    @property
    def message(self) -> TypedMessage:
        return Message(TrojanAccountPb2(password=self.password))


class ShadowsocksMethods(Enum):
    AES_128_GCM = "aes-128-gcm"
    AES_256_GCM = "aes-256-gcm"
    CHACHA20_POLY1305 = "chacha20-ietf-poly1305"
    XCHACHA20_POLY1305 = "xchacha20-poly1305"


class ShadowsocksAccount(Account):
    password: str
    method: ShadowsocksMethods = ShadowsocksMethods.CHACHA20_POLY1305

    @property
    def cipher_type(self) -> str:
        return self.method.name

    @property
    def message(self) -> TypedMessage:
        return Message(
            ShadowsocksAccountPb2(
                # legacy: cipher_type is sent as the enum *name* string, keep runtime as-is
                password=self.password,
                cipher_type=self.cipher_type,  # type: ignore[arg-type]
            )
        )
