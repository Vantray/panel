import re
from typing import ClassVar

import grpc


class XrayError(Exception):
    REGEXP: ClassVar[re.Pattern[str]]

    def __init__(self, details: str) -> None:
        self.details = details


class EmailExistsError(XrayError):
    REGEXP = re.compile(r"User (.*) already exists.")

    def __init__(self, details: str, email: str) -> None:
        self.email = email
        super().__init__(details)


class EmailNotFoundError(XrayError):
    REGEXP = re.compile(r"User (.*) not found.")

    def __init__(self, details: str, email: str) -> None:
        self.email = email
        super().__init__(details)


class TagNotFoundError(XrayError):
    REGEXP = re.compile(r"handler not found: (.*)")

    def __init__(self, details: str, tag: str) -> None:
        self.tag = tag
        super().__init__(details)


class ConnectionError(XrayError):
    REGEXP = re.compile(r"Failed to connect to remote host|Socket closed|Broken pipe")

    def __init__(self, details: str) -> None:
        super().__init__(details)


class TimeoutError(XrayError):
    REGEXP = re.compile(r"Deadline Exceeded")

    def __init__(self, details: str) -> None:
        super().__init__(details)


class UnknownError(XrayError):
    def __init__(self, details: str = "") -> None:
        super().__init__(details)


class RelatedError(XrayError):
    def __new__(cls, error: grpc.RpcError) -> XrayError:  # type: ignore[misc] # factory: returns the matching subclass
        details = error.details() or ""

        for e in (EmailExistsError, EmailNotFoundError, TagNotFoundError, ConnectionError, TimeoutError):
            m = e.REGEXP.search(details)
            if not m:
                continue

            return e(details, *m.groups())

        return UnknownError(details)
