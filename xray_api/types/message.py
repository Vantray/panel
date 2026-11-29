from typing import Any

from xray_api.proto.common.serial.typed_message_pb2 import TypedMessage


class Message:
    def __new__(cls, message: Any) -> TypedMessage:  # type: ignore[misc] # factory: returns TypedMessage, not Message
        return TypedMessage(type=message.DESCRIPTOR.full_name, value=message.SerializeToString())
