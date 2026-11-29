import json
from typing import Any


class OutlineConfiguration:
    def __init__(self) -> None:
        self.config: dict[str, Any] = {}

    def add_directly(self, data: dict[str, Any]) -> None:
        self.config.update(data)

    def render(self, reverse: bool = False) -> str:
        if reverse:
            items = list(self.config.items())
            items.reverse()
            self.config = dict(items)
        return json.dumps(self.config, indent=0)

    def make_outbound(self, remark: str, address: str, port: int, password: str, method: str) -> dict[str, Any]:
        config = {
            "method": method,
            "password": password,
            "server": address,
            "server_port": port,
            "tag": remark,
        }
        return config

    def add(self, remark: str, address: str, inbound: dict[str, Any], settings: dict[str, Any]) -> None:
        if inbound["protocol"] != "shadowsocks":
            return

        outbound = self.make_outbound(
            remark=remark,
            address=address,
            port=inbound["port"],
            password=settings["password"],
            method=settings["method"],
        )
        self.add_directly(outbound)
