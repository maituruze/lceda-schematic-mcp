"""元器件库存系统（ELEM·库）AI 接口客户端，仅依赖标准库。"""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from .config import Settings, get_settings


class ElemError(RuntimeError):
    """库存 API 调用失败。"""


class ElemClient:
    def __init__(self, settings: Settings | None = None, base: str | None = None, code: str | None = None, timeout: float = 20.0):
        resolved = settings or get_settings()
        self.base = (base or resolved.elem_base).rstrip("/")
        self.code = (code if code is not None else resolved.elem_code).strip()
        self.timeout = timeout

    def _request(self, method: str, path: str, params: dict | None = None, body: Any = None) -> dict:
        if not self.code:
            raise ElemError("未配置 ELEM_API_CODE，请在 .env 中填写库存系统 AI 授权码")
        url = f"{self.base}{path}"
        if params:
            clean = {k: v for k, v in params.items() if v is not None and v != ""}
            if clean:
                url += "?" + urllib.parse.urlencode(clean)
        data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
        request = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={
                "X-AI-Code": self.code,
                "Accept": "application/json",
                "Content-Type": "application/json",
                "User-Agent": "lceda-schematic-mcp/0.1",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:500]
            raise ElemError(f"库存 API HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise ElemError(f"库存 API 网络错误: {exc.reason}") from exc
        except json.JSONDecodeError as exc:
            raise ElemError("库存 API 返回了非 JSON 内容") from exc
        if isinstance(payload, dict) and payload.get("ok") is False:
            raise ElemError(str(payload.get("error") or payload.get("message") or "库存 API 返回失败"))
        return payload

    # ---- 只读接口 ----
    def capabilities(self) -> dict:
        return self._request("GET", "/capabilities")

    def stats(self) -> dict:
        return self._request("GET", "/stats")

    def parts(self, q: str | None = None, category: str | None = None, status: str | None = None, limit: int = 100) -> dict:
        return self._request("GET", "/parts", {"q": q, "category": category, "status": status, "limit": limit})

    def bins(self) -> dict:
        return self._request("GET", "/bins")

    def bin_detail(self, code: str) -> dict:
        return self._request("GET", f"/bins/{urllib.parse.quote(str(code))}")

    def suppliers(self, q: str | None = None, product_type: str | None = None) -> dict:
        return self._request("GET", "/suppliers", {"q": q, "type": product_type})

    def transactions(self, limit: int = 100, part_key: str | None = None, username: str | None = None) -> dict:
        return self._request("GET", "/transactions", {"limit": limit, "partKey": part_key, "username": username})

    # ---- 写入接口（调用方需确认） ----
    def adjust_part(self, part_id: str, delta: int, reason: str) -> dict:
        return self._request("POST", f"/parts/{urllib.parse.quote(str(part_id))}/adjust", body={"delta": delta, "reason": reason})

    def create_part(self, payload: dict) -> dict:
        return self._request("POST", "/parts", body=payload)

    def update_part(self, part_id: str, payload: dict) -> dict:
        return self._request("PUT", f"/parts/{urllib.parse.quote(str(part_id))}", body=payload)

    def create_bin(self, code: str, name: str = "", note: str = "") -> dict:
        return self._request("POST", "/bins", body={"code": code, "name": name, "note": note})

    def assign_bins(self, code: str, part_ids: list) -> dict:
        return self._request("POST", "/bins/assign", body={"code": code, "partIds": part_ids})

    def remove_bins(self, code: str, part_ids: list) -> dict:
        return self._request("POST", "/bins/remove", body={"code": code, "partIds": part_ids})

    def add_supplier(self, payload: dict) -> dict:
        return self._request("POST", "/suppliers", body=payload)
